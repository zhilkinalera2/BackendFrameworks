"""Модель бронирования."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from workshops.models import Workshop


class Booking(models.Model):
    """Бронь пользователя на мастер-класс.

    Отменённые брони не удаляются, а получают статус cancelled —
    так сохраняется история.
    """

    class Status(models.TextChoices):
        """Состояния брони."""

        ACTIVE = "active", "Активна"
        CANCELLED = "cancelled", "Отменена"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="пользователь",
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    workshop = models.ForeignKey(
        Workshop,
        verbose_name="мастер-класс",
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    seats = models.PositiveSmallIntegerField("мест", default=1)
    status = models.CharField(
        "статус", max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    created_at = models.DateTimeField("создана", auto_now_add=True)
    updated_at = models.DateTimeField("изменена", auto_now=True)

    class Meta:
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        ordering = ("-created_at", "-id")
        constraints = [
            # Не больше одной активной брони на пару пользователь — класс.
            models.UniqueConstraint(
                fields=("user", "workshop"),
                condition=Q(status="active"),
                name="unique_active_booking",
            ),
            models.CheckConstraint(
                condition=Q(seats__gte=1), name="booking_seats_positive"
            ),
        ]

    def __str__(self):
        return f"{self.user} — {self.workshop}"
