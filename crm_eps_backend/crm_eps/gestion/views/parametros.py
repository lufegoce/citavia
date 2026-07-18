from rest_framework import viewsets
from ..models import ParametroSistema
from ..serializers import ParametroSistemaSerializer
from ..permisos import EsAdmin


class ParametroSistemaViewSet(viewsets.ModelViewSet):
    """Configuración del sistema: solo rol admin."""
    queryset = ParametroSistema.objects.all()
    serializer_class = ParametroSistemaSerializer
    permission_classes = [EsAdmin]

    def perform_create(self, serializer):
        serializer.save(actualizado_por=self.request.user)

    def perform_update(self, serializer):
        serializer.save(actualizado_por=self.request.user)
