from rest_framework import serializers
from ..models import DocumentoTramite


class DocumentoTramiteSerializer(serializers.ModelSerializer):
    archivo_url = serializers.SerializerMethodField()
    subido_por_nombre = serializers.CharField(source='subido_por.username', read_only=True)

    class Meta:
        model = DocumentoTramite
        fields = '__all__'
        read_only_fields = ['subido_por']

    def get_archivo_url(self, obj):
        req = self.context.get('request')
        return req.build_absolute_uri(obj.archivo.url) if req and obj.archivo else None

    def validate(self, data):
        tramite = data.get('tramite') or (self.instance and self.instance.tramite)
        if tramite and tramite.tipo not in DocumentoTramite.TRAMITES_PERMITIDOS:
            raise serializers.ValidationError(
                'Solo se pueden adjuntar documentos PDF a exámenes, medicamentos y procedimientos.')
        return data
