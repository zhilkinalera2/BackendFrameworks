"""Контроллеры мастер-классов."""
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from users.permissions import IsAdminRole, IsAdminRoleOrReadOnly

from .models import Workshop
from .serializers import ParticipantSerializer, WorkshopSerializer


class WorkshopViewSet(viewsets.ModelViewSet):
    """CRUD мастер-классов.

    Просмотр открыт всем, изменения доступны только администратору.
    Параметры списка: ?search=<текст>, ?upcoming=true, ?page=<номер>.
    """

    serializer_class = WorkshopSerializer
    permission_classes = (IsAdminRoleOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ("title", "description", "location")

    def get_queryset(self):
        """Строит выборку с подсчётом занятых мест."""
        queryset = Workshop.objects.with_booked_seats()
        if self.request.query_params.get("upcoming") == "true":
            queryset = queryset.upcoming()
        return queryset

    def perform_create(self, serializer):
        """Запоминает автора мастер-класса."""
        serializer.save(created_by=self.request.user)

    @action(detail=True, permission_classes=(IsAdminRole,))
    def participants(self, request, pk=None):
        """GET /api/workshops/{id}/participants/ — кто записан."""
        bookings = (
            self.get_object()
            .bookings.filter(status="active")
            .select_related("user")
        )
        return Response(ParticipantSerializer(bookings, many=True).data)
