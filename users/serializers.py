"""Сериализаторы пользователей."""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Публичные данные профиля (без пароля и служебных полей)."""

    class Meta:
        model = User
        fields = ("id", "username", "email", "role")
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    """Регистрация. Роль клиент задать не может."""

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def validate_email(self, value):
        """Не даёт завести два аккаунта на один email в разном регистре."""
        value = value.lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Этот email уже занят.")
        return value

    def validate(self, attrs):
        """Проверяет пароль стандартными валидаторами Django."""
        candidate = User(username=attrs["username"], email=attrs["email"])
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages})
        return attrs

    def create(self, validated_data):
        """Создаёт пользователя с захешированным паролем."""
        return User.objects.create_user(**validated_data)
