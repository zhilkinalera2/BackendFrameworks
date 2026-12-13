"""Бизнес-логика мастер-классов."""
from django.db import transaction
from django.db.models import Sum
from rest_framework.exceptions import ValidationError

from .models import Workshop


def get_booked_seats(workshop):
    """Возвращает количество мест, занятых активными бронями."""
    total = workshop.bookings.filter(status="active").aggregate(
        total=Sum("seats")
    )["total"]
    return total or 0


@transaction.atomic
def update_workshop(workshop_id, data):
    """Обновляет мастер-класс, не давая урезать занятые места.

    Строка блокируется, чтобы параллельная бронь не проскочила между
    проверкой и сохранением.
    """
    workshop = Workshop.objects.select_for_update().get(pk=workshop_id)
    booked = get_booked_seats(workshop)
    if data.get("capacity", workshop.capacity) < booked:
        raise ValidationError(
            {"capacity": f"Уже забронировано мест: {booked}."}
        )
    for field, value in data.items():
        setattr(workshop, field, value)
    workshop.save()
    return workshop
