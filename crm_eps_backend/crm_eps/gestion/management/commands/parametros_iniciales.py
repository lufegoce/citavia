from django.core.management.base import BaseCommand
from gestion.models import ParametroSistema

INICIALES = [
    ('nombre_entidad', 'CRM EPS Medellín', 'Nombre que se muestra en el sistema'),
    ('dias_alerta_vencimiento', '7', 'Días de anticipación para el tablero "por vencer"'),
    ('horizonte_reporte_defecto', '30', 'Horizonte en días por defecto del módulo de reportes'),
    ('canal_notificacion_defecto', 'whatsapp', 'Canal por defecto: whatsapp, sms, telegram, email, llamada'),
    ('mensaje_recordatorio', 'Hola {nombre}, le recordamos su {tipo} el {fecha}. CRM EPS.', 'Plantilla de recordatorio'),
]


class Command(BaseCommand):
    help = 'Crea los parámetros de configuración iniciales del sistema'

    def handle(self, *args, **kwargs):
        creados = 0
        for clave, valor, desc in INICIALES:
            _, nuevo = ParametroSistema.objects.get_or_create(
                clave=clave, defaults={'valor': valor, 'descripcion': desc})
            creados += nuevo
        self.stdout.write(f'Parámetros creados: {creados} (existentes se conservan)')
