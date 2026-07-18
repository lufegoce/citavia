from django.contrib import admin
from ..models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['numero_documento', 'nombres', 'apellidos', 'eps', 'regimen', 'autorizacion_datos']
    list_filter = ['eps', 'regimen', 'autorizacion_datos']
    search_fields = ['numero_documento', 'nombres', 'apellidos']
