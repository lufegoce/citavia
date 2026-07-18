from ..models import AuditoriaAcceso, Cliente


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
