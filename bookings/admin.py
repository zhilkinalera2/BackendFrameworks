"""Бронирования в админ-панели (только просмотр)."""
from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Изменения идут только через API, чтобы не обойти проверки."""

    list_display = ("user", "workshop", "seats", "status", "created_at")
    list_filter = ("status",)
    list_select_related = ("user", "workshop")

    def has_add_permission(self, request):
        """Создание из админки отключено."""
        return False

    def has_change_permission(self, request, obj=None):
        """Редактирование из админки отключено."""
        return False
