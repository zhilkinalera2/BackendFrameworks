"""Модель мастер-класса."""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone


class WorkshopQuerySet(models.QuerySet):
    """Переиспользуемые выборки мастер-классов."""

    def with_booked_seats(self):
        """Добавляет число занятых мест одним запросом (без N+1)."""
        active = Q(bookings__status="active")
        return self.annotate(
            booked_seats=Coalesce(Sum("bookings__seats", filter=active), 0)
        ).order_by("starts_at", "id")

    def upcoming(self):
        """Только ещё не начавшиеся мастер-классы."""
        return self.filter(starts_at__gt=timezone.now())


class Workshop(models.Model):
    """Мастер-класс, на который можно забронировать места."""

    title = models.CharField("название", max_length=200)
    description = models.TextField("описание", blank=True)
    location = models.CharField("место проведения", max_length=200)
    starts_at = models.DateTimeField("начало", db_index=True)
    duration_minutes = models.PositiveIntegerField(
        "длительность, мин", validators=[MinValueValidator(1)]
    )
    capacity = models.PositiveIntegerField(
        "вместимость", validators=[MinValueValidator(1)]
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="автор",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_workshops",
    )
    created_at = models.DateTimeField("создан", auto_now_add=True)
    updated_at = models.DateTimeField("изменён", auto_now=True)

    objects = WorkshopQuerySet.as_manager()

    class Meta:
        verbose_name = "мастер-класс"
        verbose_name_plural = "мастер-классы"
        ordering = ("starts_at", "id")
        constraints = [
            models.CheckConstraint(
                condition=Q(capacity__gte=1), name="workshop_capacity_positive"
            ),
        ]

    def __str__(self):
        return self.title

    @property
    def is_past(self):
        """Начался ли мастер-класс."""
        return self.starts_at <= timezone.now()
