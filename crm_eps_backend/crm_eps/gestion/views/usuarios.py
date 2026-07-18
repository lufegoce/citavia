from rest_framework import viewsets, filters
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from ..models import Usuario
from ..serializers import UsuarioSerializer
from ..permisos import EsAdmin


class UsuarioViewSet(viewsets.ModelViewSet):
    """Administración de usuarios: solo rol admin."""
    queryset = Usuario.objects.all().order_by('username')
    serializer_class = UsuarioSerializer
    permission_classes = [EsAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['rol', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']

    def destroy(self, request, *args, **kwargs):
        """No se eliminan usuarios: se desactivan (conserva auditoría)."""
        usuario = self.get_object()
        usuario.is_active = False
        usuario.save()
        return Response(status=204)
