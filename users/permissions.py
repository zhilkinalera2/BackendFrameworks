"""Права доступа, основанные на роли пользователя."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminRole(BasePermission):
    """Доступ только для администраторов."""

    def has_permission(self, request, view):
        """Проверяет, что запрос сделан администратором."""
        user = request.user
        return bool(user and user.is_authenticated and user.is_admin_role)


class IsAdminRoleOrReadOnly(IsAdminRole):
    """Читать могут все, изменять — только администратор."""

    def has_permission(self, request, view):
        """Пропускает безопасные методы без авторизации."""
        if request.method in SAFE_METHODS:
            return True
        return super().has_permission(request, view)
