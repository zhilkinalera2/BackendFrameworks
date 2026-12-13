"""Тесты бронирования."""
from datetime import timedelta

from django.db import IntegrityError
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from users.models import User
from workshops.models import Workshop

from .models import Booking


class BookingTests(APITestCase):
    """Правила создания, изменения и отмены брони."""

    def setUp(self):
        """Два пользователя и мастер-класс на три места."""
        self.user = User.objects.create_user("a", "a@example.com", "pass")
        self.other = User.objects.create_user("b", "b@example.com", "pass")
        self.workshop = self.make_workshop(days=3)
        self.url = reverse("booking-list")
        self.client.force_authenticate(self.user)

    def make_workshop(self, days):
        """Создаёт мастер-класс со сдвигом даты от текущей."""
        return Workshop.objects.create(
            title="Керамика",
            location="Студия",
            starts_at=timezone.now() + timedelta(days=days),
            duration_minutes=60,
            capacity=3,
        )

    def book(self, seats=1, workshop=None):
        """Отправляет запрос на бронирование."""
        workshop = workshop or self.workshop
        return self.client.post(
            self.url, {"workshop_id": workshop.pk, "seats": seats}
        )

    def detail(self, booking_id):
        """Адрес конкретной брони."""
        return reverse("booking-detail", args=[booking_id])

    def test_create_returns_workshop_data(self):
        """В ответе есть данные мастер-класса и остаток мест."""
        response = self.book(seats=2)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["workshop"]["title"], "Керамика")
        self.assertEqual(response.data["workshop"]["available_seats"], 1)

    def test_anonymous_cannot_book(self):
        """Без токена бронировать нельзя."""
        self.client.force_authenticate(None)
        self.assertEqual(self.book().status_code, 401)

    def test_duplicate_rejected(self):
        """Повторная бронь на тот же класс запрещена."""
        self.book()
        self.assertEqual(self.book().status_code, 409)

    def test_duplicate_blocked_by_database(self):
        """Ограничение в БД защищает даже в обход сервиса."""
        Booking.objects.create(user=self.user, workshop=self.workshop)
        with self.assertRaises(IntegrityError):
            Booking.objects.create(user=self.user, workshop=self.workshop)

    def test_capacity(self):
        """Нельзя занять больше мест, чем есть."""
        self.book(seats=2)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.book(seats=2).status_code, 409)
        self.assertEqual(self.book(seats=1).status_code, 201)

    def test_invalid_input(self):
        """Неверное число мест и несуществующий класс."""
        self.assertEqual(self.book(seats=0).status_code, 400)
        self.assertEqual(self.book(seats=6).status_code, 400)
        response = self.client.post(self.url, {"workshop_id": 999})
        self.assertEqual(response.status_code, 400)

    def test_past_workshop(self):
        """Записаться на прошедший класс нельзя."""
        past = self.make_workshop(days=-1)
        self.assertEqual(self.book(workshop=past).status_code, 400)

    def test_change_seats(self):
        """Свои места учитываются при изменении брони."""
        booking_id = self.book(seats=2).data["id"]
        url = self.detail(booking_id)
        response = self.client.patch(url, {"seats": 3})
        self.assertEqual(response.data["seats"], 3)
        self.assertEqual(
            self.client.patch(url, {"seats": 4}).status_code, 409
        )
        self.assertEqual(self.client.patch(url, {}).status_code, 400)

    def test_cancel_frees_seats_and_allows_rebooking(self):
        """После отмены места свободны, записаться можно снова."""
        url = self.detail(self.book(seats=3).data["id"])
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(self.book(seats=3).status_code, 201)

    def test_foreign_booking_is_hidden(self):
        """Чужую бронь не видно и не отменить."""
        url = self.detail(self.book().data["id"])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).data["count"], 0)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_list_has_no_n_plus_one(self):
        """COUNT, брони и мастер-классы — всего три запроса."""
        for days in range(1, 6):
            self.book(workshop=self.make_workshop(days=days))
        with self.assertNumQueries(3):
            self.client.get(self.url)
