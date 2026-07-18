from rest_framework import serializers
from ..models import EPS


class EPSSerializer(serializers.ModelSerializer):
    class Meta:
        model = EPS
        fields = '__all__'
