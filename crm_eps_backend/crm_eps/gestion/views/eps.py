from rest_framework import viewsets
from ..models import EPS
from ..serializers import EPSSerializer
from ..permisos import PermisoPorRol


class EPSViewSet(viewsets.ModelViewSet):
    queryset = EPS.objects.all()
    serializer_class = EPSSerializer
    permission_classes = [PermisoPorRol]
