"""Команда первичного создания администратора из переменных окружения."""
import os

from django.core.management.base import BaseCommand

from users.models import User


class Command(BaseCommand):
    """python manage.py ensure_admin"""

    help = "Создаёт администратора из ADMIN_USERNAME / ADMIN_PASSWORD."

    def handle(self, *args, **options):
        """Создаёт администратора, если его ещё нет."""
        username = os.getenv("ADMIN_USERNAME")
        password = os.getenv("ADMIN_PASSWORD")
        if not username or not password:
            self.stdout.write("ADMIN_USERNAME/ADMIN_PASSWORD не заданы.")
            return
        if User.objects.filter(username=username).exists():
            self.stdout.write(f"Пользователь {username} уже существует.")
            return
        email = os.getenv("ADMIN_EMAIL", f"{username}@example.com")
        User.objects.create_superuser(username, email, password)
        self.stdout.write(self.style.SUCCESS(f"Создан админ {username}."))
