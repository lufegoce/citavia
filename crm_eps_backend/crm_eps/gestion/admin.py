from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (Usuario, EPS, Cliente, Tramite, Cita, Examen,
                     Medicamento, Procedimiento, TramiteHistorial,
                     Notificacion, AuditoriaAcceso, DocumentoTramite, ParametroSistema)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('CRM', {'fields': ('rol', 'telefono')}),)
    list_display = ['username', 'email', 'rol', 'is_active']


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['numero_documento', 'nombres', 'apellidos', 'eps', 'regimen', 'autorizacion_datos']
    list_filter = ['eps', 'regimen', 'autorizacion_datos']
    search_fields = ['numero_documento', 'nombres', 'apellidos']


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


admin.site.register(EPS)
admin.site.register(Notificacion)


@admin.register(AuditoriaAcceso)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ['fecha', 'usuario', 'accion', 'entidad', 'cliente', 'ip']
    list_filter = ['accion', 'entidad']
    readonly_fields = [f.name for f in AuditoriaAcceso._meta.fields]

    def has_add_permission(self, r):
        return False

    def has_delete_permission(self, r, obj=None):
        return False


@admin.register(ParametroSistema)
class ParametroAdmin(admin.ModelAdmin):
    list_display = ['clave', 'valor', 'descripcion', 'actualizado_en', 'actualizado_por']
    search_fields = ['clave', 'descripcion']
