from django.contrib import admin
from ..models import ParametroSistema


@admin.register(ParametroSistema)
class ParametroAdmin(admin.ModelAdmin):
    list_display = ['clave', 'valor', 'descripcion', 'actualizado_en', 'actualizado_por']
    search_fields = ['clave', 'descripcion']
