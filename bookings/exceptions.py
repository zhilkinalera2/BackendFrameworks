"""Ошибки бизнес-логики бронирования."""
from rest_framework import status
from rest_framework.exceptions import APIException


class BookingNotAllowed(APIException):
    """Действие запрещено правилами (прошедшая дата, отменённая бронь)."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Действие с бронью невозможно."


class BookingConflict(APIException):
    """Конфликт с текущим состоянием: дубль или нехватка мест."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "Конфликт бронирования."
