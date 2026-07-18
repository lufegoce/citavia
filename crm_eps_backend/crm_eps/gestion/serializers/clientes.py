from rest_framework import serializers
from ..models import Cliente


class ClienteSerializer(serializers.ModelSerializer):
    eps_nombre = serializers.CharField(source='eps.nombre', read_only=True)

    class Meta:
        model = Cliente
        fields = '__all__'

    def validate(self, data):
        if not data.get('autorizacion_datos') and not self.instance:
            raise serializers.ValidationError(
                'Se requiere autorización de tratamiento de datos (Ley 1581/2012).')
        return data
