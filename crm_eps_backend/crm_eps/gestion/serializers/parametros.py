from rest_framework import serializers
from ..models import ParametroSistema


class ParametroSistemaSerializer(serializers.ModelSerializer):
    actualizado_por_nombre = serializers.CharField(source='actualizado_por.username', read_only=True)

    class Meta:
        model = ParametroSistema
        fields = '__all__'
        read_only_fields = ['actualizado_por']
