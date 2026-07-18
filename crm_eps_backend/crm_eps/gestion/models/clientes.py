from django.db import models
from .eps import EPS
from .usuarios import Usuario


class Cliente(models.Model):
    TIPOS_DOC = [('CC', 'Cédula'), ('TI', 'Tarjeta de identidad'), ('CE', 'Cédula extranjería'),
                 ('PA', 'Pasaporte'), ('RC', 'Registro civil'), ('PT', 'Permiso temporal')]
    REGIMENES = [('contributivo', 'Contributivo'), ('subsidiado', 'Subsidiado')]

    tipo_documento = models.CharField(max_length=5, choices=TIPOS_DOC)
    numero_documento = models.CharField(max_length=20)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    # --- Datos de la cédula ---
    fecha_expedicion = models.DateField(null=True, blank=True, verbose_name='Fecha de expedición')
    lugar_expedicion = models.CharField(max_length=100, blank=True, verbose_name='Lugar de expedición')
    fecha_nacimiento = models.DateField(null=True, blank=True)
    lugar_nacimiento = models.CharField(max_length=100, blank=True)
    sexo = models.CharField(max_length=1, blank=True, choices=[('M', 'Masculino'), ('F', 'Femenino')])
    grupo_sanguineo = models.CharField(max_length=3, blank=True,
        choices=[(g, g) for g in ['O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-']])
    estatura_cm = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Estatura (cm)')
    # --- Datos demográficos ---
    estado_civil = models.CharField(max_length=15, blank=True, choices=[
        ('soltero', 'Soltero/a'), ('casado', 'Casado/a'), ('union_libre', 'Unión libre'),
        ('separado', 'Separado/a'), ('viudo', 'Viudo/a')])
    ocupacion = models.CharField(max_length=100, blank=True)
    nivel_educativo = models.CharField(max_length=20, blank=True, choices=[
        ('ninguno', 'Ninguno'), ('primaria', 'Primaria'), ('secundaria', 'Secundaria'),
        ('tecnico', 'Técnico/Tecnólogo'), ('universitario', 'Universitario'), ('posgrado', 'Posgrado')])
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=200, blank=True)
    municipio = models.CharField(max_length=100, blank=True, default='Medellín')
    comuna = models.CharField(max_length=50, blank=True)
    barrio = models.CharField(max_length=100, blank=True)
    zona = models.CharField(max_length=10, blank=True, choices=[('urbana', 'Urbana'), ('rural', 'Rural')])
    estrato = models.PositiveSmallIntegerField(null=True, blank=True, choices=[(i, str(i)) for i in range(1, 7)])
    eps = models.ForeignKey(EPS, on_delete=models.SET_NULL, null=True, related_name='clientes')
    regimen = models.CharField(max_length=15, choices=REGIMENES, blank=True)
    autorizacion_datos = models.BooleanField(default=False, help_text='Autorización tratamiento de datos - Ley 1581/2012')
    fecha_autorizacion = models.DateTimeField(null=True, blank=True)
    usuario = models.OneToOneField(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='cliente')
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('tipo_documento', 'numero_documento')
        verbose_name = 'Cliente'

    def __str__(self):
        return f'{self.nombres} {self.apellidos} ({self.numero_documento})'
