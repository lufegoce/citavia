from django.db import models


class EPS(models.Model):
    nombre = models.CharField(max_length=100)
    nit = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    canal_pqrs = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'EPS'
        verbose_name_plural = 'EPS'

    def __str__(self):
        return self.nombre
