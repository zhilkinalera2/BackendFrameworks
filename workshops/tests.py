"""Тесты мастер-классов."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from bookings.models import Booking
from users.models import User

from .models import Workshop


class WorkshopTests(APITestCase):
    """Права доступа, валидация и количество запросов."""

    def setUp(self):
        """Готовит администратора, участника и мастер-класс."""
        self.admin = User.objects.create_user(
            "boss", "boss@example.com", "pass", role=User.Role.ADMIN
        )
        self.user = User.objects.create_user("u", "u@example.com", "pass")
        self.data = {
            "title": "Гончарное дело",
            "location": "Аудитория 1",
            "starts_at": timezone.now() + timedelta(days=3),
            "duration_minutes": 90,
            "capacity": 5,
        }
        self.workshop = Workshop.objects.create(**self.data)
        self.list_url = reverse("workshop-list")
        self.detail_url = reverse("workshop-detail", args=[self.workshop.pk])

    def test_public_read(self):
        """Список и детали доступны без токена."""
        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.data["available_seats"], 5)

    def test_only_admin_can_write(self):
        """Аноним получает 401, обычный пользователь — 403."""
        response = self.client.post(self.list_url, self.data)
        self.assertEqual(response.status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(
            self.client.delete(self.detail_url).status_code, 403
        )

    def test_admin_crud(self):
        """Администратор создаёт, изменяет и удаляет."""
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, self.data)
        self.assertEqual(response.status_code, 201)
        response = self.client.put(
            self.detail_url, {**self.data, "title": "Новое"}
        )
        self.assertEqual(response.data["title"], "Новое")
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, 204)

    def test_past_date_rejected(self):
        """Нельзя создать мастер-класс в прошлом."""
        self.client.force_authenticate(self.admin)
        data = {**self.data, "starts_at": timezone.now() - timedelta(days=1)}
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, 400)

    def test_capacity_not_below_booked(self):
        """Вместимость нельзя сделать меньше числа занятых мест."""
        Booking.objects.create(
            user=self.user, workshop=self.workshop, seats=3
        )
        self.client.force_authenticate(self.admin)
        response = self.client.patch(self.detail_url, {"capacity": 2})
        self.assertEqual(response.status_code, 400)

    def test_list_has_no_n_plus_one(self):
        """Число запросов не зависит от количества записей."""
        for _ in range(5):
            Workshop.objects.create(**self.data)
        # Один запрос на COUNT пагинации и один на саму выборку.
        with self.assertNumQueries(2):
            self.client.get(self.list_url)
