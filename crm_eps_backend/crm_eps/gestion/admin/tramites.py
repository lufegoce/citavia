from django.contrib import admin
from ..models import Tramite, Cita, Examen, Medicamento, Procedimiento, TramiteHistorial, DocumentoTramite


class CitaInline(admin.StackedInline):
    model = Cita


class ExamenInline(admin.StackedInline):
    model = Examen


class MedicamentoInline(admin.StackedInline):
    model = Medicamento


class ProcedimientoInline(admin.StackedInline):
    model = Procedimiento


class DocumentoInline(admin.TabularInline):
    model = DocumentoTramite
    extra = 0


class HistorialInline(admin.TabularInline):
    model = TramiteHistorial
    extra = 0
    readonly_fields = ['estado_anterior', 'estado_nuevo', 'usuario', 'fecha']


@admin.register(Tramite)
class TramiteAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'tipo', 'estado', 'prioridad', 'fecha_limite', 'gestor']
    list_filter = ['tipo', 'estado', 'prioridad']
    search_fields = ['cliente__nombres', 'cliente__apellidos', 'cliente__numero_documento']
    inlines = [CitaInline, ExamenInline, MedicamentoInline, ProcedimientoInline, DocumentoInline, HistorialInline]
