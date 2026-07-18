from rest_framework import serializers
from ..models import Tramite, Cita, Examen, Medicamento, Procedimiento, TramiteHistorial
from .documentos import DocumentoTramiteSerializer


class CitaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cita
        exclude = ['tramite']


class ExamenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Examen
        exclude = ['tramite']


class MedicamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicamento
        exclude = ['tramite']


class ProcedimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Procedimiento
        exclude = ['tramite']


class TramiteHistorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = TramiteHistorial
        fields = '__all__'


class TramiteSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.__str__', read_only=True)
    cita = CitaSerializer(required=False)
    examen = ExamenSerializer(required=False)
    medicamento = MedicamentoSerializer(required=False)
    procedimiento = ProcedimientoSerializer(required=False)
    historial = TramiteHistorialSerializer(many=True, read_only=True)
    documentos = DocumentoTramiteSerializer(many=True, read_only=True)

    class Meta:
        model = Tramite
        fields = '__all__'

    DETALLES = {'cita': (Cita, 'cita'), 'examen': (Examen, 'examen'),
                'medicamento': (Medicamento, 'medicamento'),
                'procedimiento': (Procedimiento, 'procedimiento')}

    def create(self, validated_data):
        detalle_data = validated_data.pop(validated_data.get('tipo'), None)
        tramite = Tramite.objects.create(**{k: v for k, v in validated_data.items()
                                            if k not in self.DETALLES})
        if detalle_data is not None:
            modelo, _ = self.DETALLES[tramite.tipo]
            modelo.objects.create(tramite=tramite, **detalle_data)
        return tramite

    def update(self, instance, validated_data):
        detalle_data = validated_data.pop(instance.tipo, None)
        for k, v in validated_data.items():
            if k not in self.DETALLES:
                setattr(instance, k, v)
        instance.save()
        if detalle_data is not None:
            modelo, rel = self.DETALLES[instance.tipo]
            obj, _ = modelo.objects.get_or_create(tramite=instance,
                defaults={f: detalle_data.get(f) for f in detalle_data})
            for k, v in detalle_data.items():
                setattr(obj, k, v)
            obj.save()
        return instance
