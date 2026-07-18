from django.contrib import admin
from ..models import AuditoriaAcceso


@admin.register(AuditoriaAcceso)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ['fecha', 'usuario', 'accion', 'entidad', 'cliente', 'ip']
    list_filter = ['accion', 'entidad']
    readonly_fields = [f.name for f in AuditoriaAcceso._meta.fields]

    def has_add_permission(self, r):
        return False

    def has_delete_permission(self, r, obj=None):
        return False
