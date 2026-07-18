from django.db import models
from .clientes import Cliente
from .usuarios import Usuario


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
