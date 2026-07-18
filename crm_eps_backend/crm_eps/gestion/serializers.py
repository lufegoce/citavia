from rest_framework import serializers
from .models import (Usuario, EPS, Cliente, Tramite, Cita, Examen,
                     Medicamento, Procedimiento, TramiteHistorial, Notificacion, DocumentoTramite,
                     ParametroSistema)


class EPSSerializer(serializers.ModelSerializer):
    class Meta:
        model = EPS
        fields = '__all__'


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


class NotificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacion
        fields = '__all__'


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


class UsuarioSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, style={'input_type': 'password'})

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'rol', 'telefono', 'is_active', 'last_login', 'password']
        read_only_fields = ['last_login']

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        if not password:
            raise serializers.ValidationError({'password': 'La contraseña es obligatoria al crear un usuario.'})
        usuario = Usuario(**validated_data)
        usuario.set_password(password)
        usuario.save()
        return usuario

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class ParametroSistemaSerializer(serializers.ModelSerializer):
    actualizado_por_nombre = serializers.CharField(source='actualizado_por.username', read_only=True)

    class Meta:
        model = ParametroSistema
        fields = '__all__'
        read_only_fields = ['actualizado_por']
