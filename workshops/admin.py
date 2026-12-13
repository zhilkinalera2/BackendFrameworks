"""Мастер-классы в админ-панели."""
from django.contrib import admin

from .models import Workshop


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    """Список мастер-классов с поиском."""

    list_display = ("title", "starts_at", "location", "capacity")
    search_fields = ("title", "location")
    exclude = ("created_by",)
    # Вместимость меняется только через API: там есть проверка занятых мест.

    def get_readonly_fields(self, request, obj=None):
        """Запрещает менять вместимость у существующей записи."""
        return ("capacity",) if obj else ()
