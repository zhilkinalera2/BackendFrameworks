"""Конфигурация приложения бронирований."""
from django.apps import AppConfig


class BookingsConfig(AppConfig):
    """Бронирования мест на мастер-классы."""

    name = "bookings"
    verbose_name = "Бронирования"
