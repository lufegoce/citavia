from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


class MeView(APIView):
    """Datos del usuario autenticado (para el frontend)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({'id': u.id, 'username': u.username, 'rol': getattr(u, 'rol', ''),
                         'nombre': u.get_full_name() or u.username,
                         'es_admin': u.is_superuser or getattr(u, 'rol', '') == 'admin'})
