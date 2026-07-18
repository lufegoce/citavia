from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    ROLES = [('admin', 'Administrador'), ('gestor', 'Gestor'), ('cliente', 'Cliente')]
    rol = models.CharField(max_length=20, choices=ROLES, default='gestor')
    telefono = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'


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


class Tramite(models.Model):
    TIPOS = [('cita', 'Cita'), ('examen', 'Examen'), ('medicamento', 'Medicamento'), ('procedimiento', 'Procedimiento')]
    ESTADOS = [('solicitado', 'Solicitado'), ('autorizado', 'Autorizado'), ('agendado', 'Agendado'),
               ('cumplido', 'Cumplido'), ('vencido', 'Vencido'), ('cancelado', 'Cancelado')]
    PRIORIDADES = [('baja', 'Baja'), ('media', 'Media'), ('alta', 'Alta'), ('urgente', 'Urgente')]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='tramites')
    gestor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='tramites_asignados')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    descripcion = models.TextField(blank=True)
    prioridad = models.CharField(max_length=10, choices=PRIORIDADES, default='media')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='solicitado')
    fecha_solicitud = models.DateField(auto_now_add=True)
    fecha_limite = models.DateField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Trámite'
        ordering = ['-creado_en']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} [{self.estado}]'

    def save(self, *args, **kwargs):
        if self.pk:
            anterior = Tramite.objects.get(pk=self.pk)
            if anterior.estado != self.estado:
                super().save(*args, **kwargs)
                TramiteHistorial.objects.create(
                    tramite=self, estado_anterior=anterior.estado, estado_nuevo=self.estado)
                return
        super().save(*args, **kwargs)


class Cita(models.Model):
    MODALIDADES = [('presencial', 'Presencial'), ('telemedicina', 'Telemedicina')]
    tramite = models.OneToOneField(Tramite, on_delete=models.CASCADE, primary_key=True, related_name='cita')
    especialidad = models.CharField(max_length=100, blank=True)
    profesional = models.CharField(max_length=150, blank=True)
    ips_nombre = models.CharField(max_length=150, blank=True)
    fecha_hora = models.DateTimeField(null=True, blank=True)
    modalidad = models.CharField(max_length=15, choices=MODALIDADES, blank=True)


class Examen(models.Model):
    tramite = models.OneToOneField(Tramite, on_delete=models.CASCADE, primary_key=True, related_name='examen')
    nombre_examen = models.CharField(max_length=200)
    codigo_cups = models.CharField(max_length=10, blank=True)
    ips_nombre = models.CharField(max_length=150, blank=True)
    fecha_toma = models.DateTimeField(null=True, blank=True)
    resultado_url = models.URLField(blank=True)


class Medicamento(models.Model):
    tramite = models.OneToOneField(Tramite, on_delete=models.CASCADE, primary_key=True, related_name='medicamento')
    nombre_medicamento = models.CharField(max_length=200)
    codigo_mipres = models.CharField(max_length=30, blank=True)
    cantidad = models.PositiveIntegerField(null=True, blank=True)
    frecuencia = models.CharField(max_length=100, blank=True)
    farmacia_entrega = models.CharField(max_length=150, blank=True)
    fecha_entrega = models.DateField(null=True, blank=True)


class Procedimiento(models.Model):
    tramite = models.OneToOneField(Tramite, on_delete=models.CASCADE, primary_key=True, related_name='procedimiento')
    nombre_procedimiento = models.CharField(max_length=200)
    codigo_cups = models.CharField(max_length=10, blank=True)
    ips_nombre = models.CharField(max_length=150, blank=True)
    fecha_programada = models.DateTimeField(null=True, blank=True)
    requiere_preparacion = models.BooleanField(default=False)
    instrucciones = models.TextField(blank=True)


class TramiteHistorial(models.Model):
    tramite = models.ForeignKey(Tramite, on_delete=models.CASCADE, related_name='historial')
    estado_anterior = models.CharField(max_length=20, blank=True)
    estado_nuevo = models.CharField(max_length=20)
    observacion = models.TextField(blank=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']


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


def validar_pdf(archivo):
    from django.core.exceptions import ValidationError
    if not archivo.name.lower().endswith('.pdf'):
        raise ValidationError('Solo se permiten archivos PDF.')
    if archivo.size > 10 * 1024 * 1024:
        raise ValidationError('El archivo no puede superar 10 MB.')


class DocumentoTramite(models.Model):
    TIPOS_DOC = [('resultado', 'Resultado'), ('formula', 'Fórmula médica'),
                 ('autorizacion', 'Autorización'), ('orden', 'Orden médica'), ('otro', 'Otro')]
    TRAMITES_PERMITIDOS = ('examen', 'medicamento', 'procedimiento')

    tramite = models.ForeignKey(Tramite, on_delete=models.CASCADE, related_name='documentos')
    archivo = models.FileField(upload_to='documentos/%Y/%m/', validators=[validar_pdf])
    nombre = models.CharField(max_length=150, blank=True)
    tipo_documento = models.CharField(max_length=20, choices=TIPOS_DOC, default='otro')
    subido_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Documento de trámite'
        verbose_name_plural = 'Documentos de trámite'
        ordering = ['-fecha']

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.tramite_id and self.tramite.tipo not in self.TRAMITES_PERMITIDOS:
            raise ValidationError('Solo se pueden adjuntar documentos a exámenes, medicamentos y procedimientos.')

    def __str__(self):
        return self.nombre or self.archivo.name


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
