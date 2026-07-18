from django.db import models
from .usuarios import Usuario


class ParametroSistema(models.Model):
    """Configuración del sistema en pares clave-valor."""
    clave = models.CharField(max_length=60, unique=True)
    valor = models.CharField(max_length=300)
    descripcion = models.CharField(max_length=200, blank=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    actualizado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = 'Parámetro del sistema'
        verbose_name_plural = 'Parámetros del sistema'
        ordering = ['clave']

    def __str__(self):
        return f'{self.clave} = {self.valor}'

    @classmethod
    def obtener(cls, clave, defecto=None):
        p = cls.objects.filter(clave=clave).first()
        return p.valor if p else defecto
