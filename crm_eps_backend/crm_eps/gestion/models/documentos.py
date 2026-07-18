from django.db import models
from .tramites import Tramite
from .usuarios import Usuario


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
