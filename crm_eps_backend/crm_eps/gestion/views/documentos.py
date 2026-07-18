from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from ..models import DocumentoTramite
from ..serializers import DocumentoTramiteSerializer
from ..permisos import PermisoPorRol


class DocumentoTramiteViewSet(viewsets.ModelViewSet):
    queryset = DocumentoTramite.objects.select_related('tramite', 'subido_por').all()
    serializer_class = DocumentoTramiteSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['tramite', 'tipo_documento']

    def perform_create(self, serializer):
        serializer.save(subido_por=self.request.user if self.request.user.is_authenticated else None)
