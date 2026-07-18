from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from ..models import Cliente
from ..serializers import ClienteSerializer
from ..permisos import PermisoPorRol
from .auditoria import AuditoriaMixin


class ClienteViewSet(AuditoriaMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.select_related('eps').all()
    serializer_class = ClienteSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['eps', 'regimen', 'tipo_documento']
    search_fields = ['nombres', 'apellidos', 'numero_documento', 'email']
