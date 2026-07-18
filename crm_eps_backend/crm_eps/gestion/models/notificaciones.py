from django.db import models
from .tramites import Tramite


class Notificacion(models.Model):
    CANALES = [('whatsapp', 'WhatsApp'), ('sms', 'SMS'), ('telegram', 'Telegram'),
               ('email', 'Email'), ('llamada', 'Llamada telefónica')]
    tramite = models.ForeignKey(Tramite, on_delete=models.CASCADE, related_name='notificaciones')
    canal = models.CharField(max_length=15, choices=CANALES)
    mensaje = models.TextField()
    programada = models.DateTimeField()
    enviada = models.BooleanField(default=False)
    enviada_en = models.DateTimeField(null=True, blank=True)
    intentos = models.PositiveSmallIntegerField(default=0)
    error = models.TextField(blank=True)
