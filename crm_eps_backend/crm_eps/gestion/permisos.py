from rest_framework.permissions import BasePermission, SAFE_METHODS


class EsAdmin(BasePermission):
    """Solo usuarios con rol admin (o superusuario)."""
    message = 'Se requiere rol de administrador.'

    def has_permission(self, request, view):
        u = request.user
        return u.is_authenticated and (u.is_superuser or getattr(u, 'rol', '') == 'admin')


class PermisoPorRol(BasePermission):
    """admin y gestor: acceso completo · cliente: solo lectura."""
    message = 'Su rol no permite esta acción.'

    def has_permission(self, request, view):
        u = request.user
        if not u.is_authenticated:
            return False
        if u.is_superuser or getattr(u, 'rol', '') in ('admin', 'gestor'):
            return True
        return request.method in SAFE_METHODS  # rol cliente: solo consulta
