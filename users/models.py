"""Модель пользователя с ролями."""
from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class CustomUserManager(UserManager):
    """Менеджер, выдающий суперпользователю роль администратора."""

    def create_superuser(self, username, email=None, password=None, **extra):
        """Создаёт суперпользователя с ролью admin."""
        extra.setdefault("role", User.Role.ADMIN)
        return super().create_superuser(username, email, password, **extra)


class User(AbstractUser):
    """Пользователь системы: обычный участник или администратор."""

    class Role(models.TextChoices):
        """Доступные роли."""

        USER = "user", "Пользователь"
        ADMIN = "admin", "Администратор"

    email = models.EmailField("email", unique=True)
    role = models.CharField(
        "роль", max_length=10, choices=Role.choices, default=Role.USER
    )

    objects = CustomUserManager()

    @property
    def is_admin_role(self):
        """Есть ли у пользователя права администратора."""
        return self.role == self.Role.ADMIN or self.is_superuser
