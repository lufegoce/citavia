"""
Envía las notificaciones programadas cuya hora ya llegó.
Ejecutar cada minuto vía cron:  * * * * * python manage.py enviar_notificaciones
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from gestion.models import Notificacion
from gestion.servicios.notificaciones import despachar, ErrorEnvio

MAX_INTENTOS = 3


class Command(BaseCommand):
    help = 'Despacha notificaciones pendientes (WhatsApp, SMS, Telegram, email, llamada)'

    def handle(self, *args, **kwargs):
        pendientes = Notificacion.objects.filter(
            enviada=False, programada__lte=timezone.now(),
            intentos__lt=MAX_INTENTOS).select_related('tramite__cliente')
        ok = fallo = 0
        for n in pendientes:
            try:
                despachar(n)
                ok += 1
            except (ErrorEnvio, Exception) as e:
                n.intentos += 1
                n.error = str(e)[:500]
                n.save()
                fallo += 1
        self.stdout.write(f'Enviadas: {ok} · Fallidas: {fallo}')
