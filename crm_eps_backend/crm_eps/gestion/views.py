from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta
from .models import (EPS, Cliente, Tramite, Notificacion, AuditoriaAcceso,
                     DocumentoTramite, ParametroSistema, Usuario)
from .serializers import (EPSSerializer, ClienteSerializer, TramiteSerializer,
                          NotificacionSerializer, DocumentoTramiteSerializer,
                          UsuarioSerializer, ParametroSistemaSerializer)
from .permisos import EsAdmin, PermisoPorRol


class AuditoriaMixin:
    """Registra accesos a datos de clientes (Ley 1581/2012)."""
    def _auditar(self, accion, cliente_id=None):
        AuditoriaAcceso.objects.create(
            usuario=self.request.user if self.request.user.is_authenticated else None,
            cliente_id=cliente_id,
            accion=accion,
            entidad=self.queryset.model.__name__,
            ip=self.request.META.get('REMOTE_ADDR'))

    def retrieve(self, request, *args, **kwargs):
        resp = super().retrieve(request, *args, **kwargs)
        cid = kwargs.get('pk') if self.queryset.model is Cliente else None
        self._auditar('consulta', cid)
        return resp


class EPSViewSet(viewsets.ModelViewSet):
    queryset = EPS.objects.all()
    serializer_class = EPSSerializer
    permission_classes = [PermisoPorRol]


class ClienteViewSet(AuditoriaMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.select_related('eps').all()
    serializer_class = ClienteSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['eps', 'regimen', 'tipo_documento']
    search_fields = ['nombres', 'apellidos', 'numero_documento', 'email']


class TramiteViewSet(viewsets.ModelViewSet):
    queryset = Tramite.objects.select_related('cliente', 'gestor').prefetch_related('historial').all()
    serializer_class = TramiteSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['tipo', 'estado', 'prioridad', 'cliente', 'gestor']
    ordering_fields = ['fecha_limite', 'creado_en', 'prioridad']

    @action(detail=False, methods=['get'])
    def por_vencer(self, request):
        """Trámites activos con fecha límite en los próximos 7 días."""
        limite = timezone.now().date() + timedelta(days=7)
        qs = self.get_queryset().filter(
            fecha_limite__lte=limite,
            estado__in=['solicitado', 'autorizado', 'agendado'])
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=['get'])
    def reporte(self, request):
        """Reporte de próximos eventos por cliente o EPS.
        Params: ?cliente=&eps=&tipo=&estado=&dias=30 (horizonte; 0 = sin límite)"""
        qs = self.get_queryset().select_related('cliente__eps', 'cita', 'examen',
                                                'medicamento', 'procedimiento')
        if request.query_params.get('cliente'):
            qs = qs.filter(cliente_id=request.query_params['cliente'])
        if request.query_params.get('eps'):
            qs = qs.filter(cliente__eps_id=request.query_params['eps'])
        if request.query_params.get('tipo'):
            qs = qs.filter(tipo=request.query_params['tipo'])
        if request.query_params.get('estado'):
            qs = qs.filter(estado=request.query_params['estado'])
        else:
            qs = qs.exclude(estado__in=['cumplido', 'cancelado'])

        hoy = timezone.now().date()
        dias = int(request.query_params.get('dias', 30))
        filas = []
        for t in qs:
            fecha = None
            if t.tipo == 'cita' and getattr(t, 'cita', None) and t.cita.fecha_hora:
                fecha = t.cita.fecha_hora.date()
            elif t.tipo == 'examen' and getattr(t, 'examen', None) and t.examen.fecha_toma:
                fecha = t.examen.fecha_toma.date()
            elif t.tipo == 'procedimiento' and getattr(t, 'procedimiento', None) and t.procedimiento.fecha_programada:
                fecha = t.procedimiento.fecha_programada.date()
            elif t.tipo == 'medicamento' and getattr(t, 'medicamento', None) and t.medicamento.fecha_entrega:
                fecha = t.medicamento.fecha_entrega
            fecha = fecha or t.fecha_limite
            if not fecha or fecha < hoy:
                continue
            if dias and (fecha - hoy).days > dias:
                continue
            filas.append({
                'tramite_id': t.id,
                'cliente_id': t.cliente_id,
                'cliente': str(t.cliente),
                'documento': f'{t.cliente.tipo_documento} {t.cliente.numero_documento}',
                'telefono': t.cliente.telefono,
                'eps': t.cliente.eps.nombre if t.cliente.eps else '',
                'tipo': t.tipo,
                'estado': t.estado,
                'prioridad': t.prioridad,
                'fecha': fecha.isoformat(),
                'dias_restantes': (fecha - hoy).days,
            })
        filas.sort(key=lambda f: f['fecha'])
        return Response(filas)

    @action(detail=False, methods=['get'])
    def calendario(self, request):
        """Eventos con fecha para vista de calendario. Params: ?anio=2026&mes=8"""
        from django.db.models import Q
        anio = int(request.query_params.get('anio', timezone.now().year))
        mes = int(request.query_params.get('mes', timezone.now().month))
        qs = self.get_queryset().filter(
            Q(cita__fecha_hora__year=anio, cita__fecha_hora__month=mes) |
            Q(examen__fecha_toma__year=anio, examen__fecha_toma__month=mes) |
            Q(procedimiento__fecha_programada__year=anio, procedimiento__fecha_programada__month=mes) |
            Q(medicamento__fecha_entrega__year=anio, medicamento__fecha_entrega__month=mes) |
            Q(fecha_limite__year=anio, fecha_limite__month=mes)
        ).select_related('cliente', 'cita', 'examen', 'medicamento', 'procedimiento').distinct()
        eventos = []
        for t in qs:
            fecha = None
            if t.tipo == 'cita' and getattr(t, 'cita', None) and t.cita.fecha_hora:
                fecha = t.cita.fecha_hora.isoformat()
            elif t.tipo == 'examen' and getattr(t, 'examen', None) and t.examen.fecha_toma:
                fecha = t.examen.fecha_toma.isoformat()
            elif t.tipo == 'procedimiento' and getattr(t, 'procedimiento', None) and t.procedimiento.fecha_programada:
                fecha = t.procedimiento.fecha_programada.isoformat()
            elif t.tipo == 'medicamento' and getattr(t, 'medicamento', None) and t.medicamento.fecha_entrega:
                fecha = t.medicamento.fecha_entrega.isoformat()
            eventos.append({
                'id': t.id, 'tipo': t.tipo, 'estado': t.estado,
                'cliente': str(t.cliente), 'fecha': fecha,
                'fecha_limite': t.fecha_limite.isoformat() if t.fecha_limite else None})
        return Response(eventos)

    @action(detail=False, methods=['get'])
    def tablero(self, request):
        """Conteo por estado para dashboard."""
        from django.db.models import Count
        data = self.get_queryset().values('estado').annotate(total=Count('id'))
        return Response({d['estado']: d['total'] for d in data})


class NotificacionViewSet(viewsets.ModelViewSet):
    queryset = Notificacion.objects.select_related('tramite').all()
    serializer_class = NotificacionSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['enviada', 'canal']


class DocumentoTramiteViewSet(viewsets.ModelViewSet):
    queryset = DocumentoTramite.objects.select_related('tramite', 'subido_por').all()
    serializer_class = DocumentoTramiteSerializer
    permission_classes = [PermisoPorRol]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['tramite', 'tipo_documento']

    def perform_create(self, serializer):
        serializer.save(subido_por=self.request.user if self.request.user.is_authenticated else None)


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


class ParametroSistemaViewSet(viewsets.ModelViewSet):
    """Configuración del sistema: solo rol admin."""
    queryset = ParametroSistema.objects.all()
    serializer_class = ParametroSistemaSerializer
    permission_classes = [EsAdmin]

    def perform_create(self, serializer):
        serializer.save(actualizado_por=self.request.user)

    def perform_update(self, serializer):
        serializer.save(actualizado_por=self.request.user)


from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated


class MeView(APIView):
    """Datos del usuario autenticado (para el frontend)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({'id': u.id, 'username': u.username, 'rol': getattr(u, 'rol', ''),
                         'nombre': u.get_full_name() or u.username,
                         'es_admin': u.is_superuser or getattr(u, 'rol', '') == 'admin'})
