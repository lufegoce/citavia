from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from ..models import Notificacion
from ..serializers import NotificacionSerializer
from ..permisos import PermisoPorRol


class NotificacionViewSet(viewsets.ModelViewSet):
    queryset = Notificacion.objects.select_related('tramite').all()
    serializer_class = NotificacionSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['enviada', 'canal']
