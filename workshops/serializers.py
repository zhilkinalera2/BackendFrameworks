"""Сериализаторы мастер-классов."""
from django.utils import timezone
from rest_framework import serializers

from .models import Workshop
from .services import get_booked_seats, update_workshop


class WorkshopSerializer(serializers.ModelSerializer):
    """Мастер-класс с расчётом свободных мест."""

    available_seats = serializers.SerializerMethodField()

    class Meta:
        model = Workshop
        fields = (
            "id",
            "title",
            "description",
            "location",
            "starts_at",
            "duration_minutes",
            "capacity",
            "available_seats",
        )

    def get_available_seats(self, workshop):
        """Берёт готовую аннотацию, а если её нет — считает запросом."""
        booked = getattr(workshop, "booked_seats", None)
        if booked is None:
            booked = get_booked_seats(workshop)
        return workshop.capacity - booked

    def validate_starts_at(self, value):
        """Запрещает назначать начало в прошлом."""
        unchanged = self.instance and self.instance.starts_at == value
        if not unchanged and value <= timezone.now():
            raise serializers.ValidationError("Дата должна быть в будущем.")
        return value

    def update(self, instance, validated_data):
        """Передаёт изменение в сервисный слой."""
        return update_workshop(instance.pk, validated_data)


class ParticipantSerializer(serializers.Serializer):
    """Строка списка участников (только для администратора)."""

    booking_id = serializers.IntegerField(source="id")
    username = serializers.CharField(source="user.username")
    email = serializers.EmailField(source="user.email")
    seats = serializers.IntegerField()
