"""Контроллеры бронирований."""
from django.db.models import Prefetch
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from workshops.models import Workshop

from .models import Booking
from .serializers import (
    BookingCreateSerializer,
    BookingReadSerializer,
    BookingUpdateSerializer,
)
from .services import cancel_booking


class BookingViewSet(viewsets.ModelViewSet):
    """CRUD собственных бронирований авторизованного пользователя.

    Чужие брони не попадают в выборку, поэтому на них возвращается 404.
    Параметр списка: ?status=active|cancelled.
    """

    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        """Брони текущего пользователя с подгруженными мастер-классами."""
        workshops = Prefetch(
            "workshop", queryset=Workshop.objects.with_booked_seats()
        )
        queryset = Booking.objects.filter(
            user=self.request.user
        ).prefetch_related(workshops)
        status_filter = self.request.query_params.get("status")
        if self.action == "list" and status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset

    def get_serializer_class(self):
        """Выбирает сериализатор под действие."""
        if self.action == "create":
            return BookingCreateSerializer
        if self.action in ("update", "partial_update"):
            return BookingUpdateSerializer
        return BookingReadSerializer

    def _read_response(self, booking_id, status_code=status.HTTP_200_OK):
        """Возвращает бронь в полном виде после изменения."""
        booking = self.get_queryset().get(pk=booking_id)
        data = BookingReadSerializer(booking).data
        return Response(data, status=status_code)

    def create(self, request, *args, **kwargs):
        """POST /api/bookings/"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save(user=request.user)
        return self._read_response(booking.pk, status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        """PUT и PATCH /api/bookings/{id}/"""
        serializer = self.get_serializer(
            self.get_object(),
            data=request.data,
            partial=kwargs.get("partial", False),
        )
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return self._read_response(booking.pk)

    def perform_destroy(self, instance):
        """DELETE /api/bookings/{id}/ — отмена брони."""
        cancel_booking(instance.pk)
