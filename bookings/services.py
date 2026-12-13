"""Бизнес-логика бронирования.

Все операции, меняющие число занятых мест, выполняются в транзакции и
блокируют строку мастер-класса (SELECT ... FOR UPDATE в PostgreSQL).
Поэтому два одновременных запроса не могут занять одно и то же место.
"""
from django.db import transaction

from workshops.models import Workshop
from workshops.services import get_booked_seats

from .exceptions import BookingConflict, BookingNotAllowed
from .models import Booking


def _lock_workshop(workshop_id):
    """Блокирует мастер-класс до конца транзакции."""
    return Workshop.objects.select_for_update().get(pk=workshop_id)


def _ensure_not_started(workshop):
    """Запрещает операции с уже прошедшими мастер-классами."""
    if workshop.is_past:
        raise BookingNotAllowed("Мастер-класс уже начался или прошёл.")


def _ensure_enough_seats(workshop, requested, already_held=0):
    """Проверяет вместимость с учётом мест, уже занятых этой бронью."""
    free = workshop.capacity - get_booked_seats(workshop) + already_held
    if requested > free:
        raise BookingConflict(f"Недостаточно свободных мест: {free}.")


def _ensure_active(booking):
    """Запрещает менять отменённую бронь."""
    if booking.status != Booking.Status.ACTIVE:
        raise BookingNotAllowed("Бронь уже отменена.")


@transaction.atomic
def create_booking(user, workshop, seats):
    """Создаёт бронь после всех проверок."""
    workshop = _lock_workshop(workshop.pk)
    _ensure_not_started(workshop)
    duplicate = Booking.objects.filter(
        user=user, workshop=workshop, status=Booking.Status.ACTIVE
    )
    if duplicate.exists():
        raise BookingConflict("Вы уже записаны на этот мастер-класс.")
    _ensure_enough_seats(workshop, seats)
    return Booking.objects.create(user=user, workshop=workshop, seats=seats)


@transaction.atomic
def change_seats(booking_id, seats):
    """Меняет количество мест в активной брони."""
    booking = Booking.objects.get(pk=booking_id)
    workshop = _lock_workshop(booking.workshop_id)
    # Перечитываем бронь уже под блокировкой: её могли отменить.
    booking.refresh_from_db()
    _ensure_active(booking)
    _ensure_not_started(workshop)
    _ensure_enough_seats(workshop, seats, already_held=booking.seats)
    booking.seats = seats
    booking.save(update_fields=("seats", "updated_at"))
    return booking


@transaction.atomic
def cancel_booking(booking_id):
    """Отменяет бронь и тем самым освобождает места."""
    booking = Booking.objects.get(pk=booking_id)
    workshop = _lock_workshop(booking.workshop_id)
    booking.refresh_from_db()
    _ensure_active(booking)
    _ensure_not_started(workshop)
    booking.status = Booking.Status.CANCELLED
    booking.save(update_fields=("status", "updated_at"))
