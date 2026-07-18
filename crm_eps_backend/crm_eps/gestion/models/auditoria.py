from django.db import models
from .usuarios import Usuario
from .clientes import Cliente


class AuditoriaAcceso(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True)
    accion = models.CharField(max_length=20)
    entidad = models.CharField(max_length=50)
    detalle = models.JSONField(null=True, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Auditoría de acceso'
        verbose_name_plural = 'Auditorías de acceso'
