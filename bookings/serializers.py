"""Сериализаторы бронирований."""
from django.conf import settings
from rest_framework import serializers

from workshops.models import Workshop
from workshops.serializers import WorkshopSerializer

from .models import Booking
from .services import change_seats, create_booking


def seats_field(**kwargs):
    """Поле количества мест с общими ограничениями."""
    return serializers.IntegerField(
        min_value=1, max_value=settings.MAX_SEATS_PER_BOOKING, **kwargs
    )


class BookingReadSerializer(serializers.ModelSerializer):
    """Бронь вместе с данными мастер-класса."""

    workshop = WorkshopSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = ("id", "workshop", "seats", "status", "created_at")


class BookingCreateSerializer(serializers.Serializer):
    """Входные данные для новой брони."""

    workshop_id = serializers.PrimaryKeyRelatedField(
        queryset=Workshop.objects.all(), source="workshop"
    )
    seats = seats_field(default=1)

    def create(self, validated_data):
        """Делегирует создание сервису."""
        return create_booking(**validated_data)


class BookingUpdateSerializer(serializers.Serializer):
    """Изменить можно только количество мест."""

    seats = seats_field(required=True)

    def validate(self, attrs):
        """PATCH без поля seats не имеет смысла."""
        if "seats" not in attrs:
            raise serializers.ValidationError(
                {"seats": "Обязательное поле."}
            )
        return attrs

    def update(self, instance, validated_data):
        """Делегирует изменение сервису."""
        return change_seats(instance.pk, validated_data["seats"])
