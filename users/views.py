"""Контроллеры регистрации, входа, выхода и профиля."""
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer, UserSerializer


def build_auth_response(user, status_code=status.HTTP_200_OK):
    """Формирует ответ с токеном и данными пользователя."""
    token, _ = Token.objects.get_or_create(user=user)
    data = {"token": token.key, "user": UserSerializer(user).data}
    return Response(data, status=status_code)


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — регистрация с выдачей токена."""

    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()

    def create(self, request, *args, **kwargs):
        """Создаёт пользователя и сразу возвращает токен."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return build_auth_response(user, status.HTTP_201_CREATED)


class LoginView(ObtainAuthToken):
    """POST /api/auth/login/ — вход по логину и паролю."""

    def post(self, request, *args, **kwargs):
        """Проверяет учётные данные и возвращает токен."""
        serializer = self.serializer_class(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        return build_auth_response(serializer.validated_data["user"])


class LogoutView(APIView):
    """POST /api/auth/logout/ — удаление токена."""

    def post(self, request):
        """Отзывает токен текущего пользователя."""
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(generics.RetrieveAPIView):
    """GET /api/auth/me/ — данные текущего пользователя."""

    serializer_class = UserSerializer

    def get_object(self):
        """Возвращает автора запроса."""
        return self.request.user
