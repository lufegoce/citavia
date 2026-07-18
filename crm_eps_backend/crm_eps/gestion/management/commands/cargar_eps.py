from django.core.management.base import BaseCommand
from gestion.models import EPS

EPS_MEDELLIN = [
    ('EPS Sura', '890903790', '018000517070'),
    ('Salud Total', '860039891', '018000876750'),
    ('Nueva EPS', '900156264', '018000954400'),
    ('Coosalud EPS', '900226715', '018000953777'),
    ('Savia Salud EPS', '900604350', '018000423202'),
    ('Compensar EPS', '860066942', '018000519191'),
    ('Aliansalud EPS', '800251440', '018000180080'),
]


class Command(BaseCommand):
    help = 'Carga las EPS principales que operan en Medellín'

    def handle(self, *args, **kwargs):
        creadas = 0
        for nombre, nit, canal_pqrs in EPS_MEDELLIN:
            _, nuevo = EPS.objects.get_or_create(
                nombre=nombre, defaults={'nit': nit, 'canal_pqrs': canal_pqrs})
            creadas += nuevo
        self.stdout.write(f'EPS creadas: {creadas} (existentes se conservan)')
