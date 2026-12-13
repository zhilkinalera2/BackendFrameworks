"""Конфигурация приложения пользователей."""
from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Пользователи, роли и аутентификация."""

    name = "users"
    verbose_name = "Пользователи"
