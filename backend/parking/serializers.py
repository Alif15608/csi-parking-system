from rest_framework import serializers
from parking.models import (
    ParkingFacility, ParkingZone, Device, Telemetry,
    ParkingLog, Alert, ParkingTarget
)
from django.utils import timezone


class TelemetrySerializer(serializers.ModelSerializer):
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    
    class Meta:
        model = Telemetry
        fields = ['id', 'device_code', 'voltage', 'current', 'power_factor', 'timestamp']


class TelemetryInputSerializer(serializers.Serializer):
    device_code = serializers.CharField()
    voltage = serializers.FloatField()
    current = serializers.FloatField()
    power_factor = serializers.FloatField()
    timestamp = serializers.DateTimeField()
    
    def validate_device_code(self, value):
        try:
            Device.objects.get(device_code=value)
        except Device.DoesNotExist:
            raise serializers.ValidationError(f"Device {value} does not exist")
        return value
    
    def validate_timestamp(self, value):
        # Allow timestamps within 1 hour window
        now = timezone.now()
        if (now - value).total_seconds() > 3600:
            raise serializers.ValidationError("Timestamp too old (max 1 hour)")
        return value


class BulkTelemetryInputSerializer(serializers.Serializer):
    telemetries = TelemetryInputSerializer(many=True)


class ParkingLogSerializer(serializers.ModelSerializer):
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    
    class Meta:
        model = ParkingLog
        fields = ['id', 'device_code', 'is_occupied', 'timestamp']


class ParkingLogInputSerializer(serializers.Serializer):
    device_code = serializers.CharField()
    is_occupied = serializers.BooleanField()
    timestamp = serializers.DateTimeField()
    
    def validate_device_code(self, value):
        try:
            Device.objects.get(device_code=value)
        except Device.DoesNotExist:
            raise serializers.ValidationError(f"Device {value} does not exist")
        return value


class AlertSerializer(serializers.ModelSerializer):
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    
    class Meta:
        model = Alert
        fields = ['id', 'device_code', 'alert_type', 'severity', 'message', 'is_acknowledged', 'timestamp']


class DeviceSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    health_score = serializers.SerializerMethodField()
    
    class Meta:
        model = Device
        fields = ['device_code', 'zone_name', 'slot_number', 'is_active', 'last_seen', 'health_score']
    
    def get_health_score(self, obj):
        return obj.get_health_score()


class ParkingZoneSerializer(serializers.ModelSerializer):
    current_occupancy = serializers.SerializerMethodField()
    devices = DeviceSerializer(many=True, read_only=True)
    
    class Meta:
        model = ParkingZone
        fields = ['id', 'name', 'total_slots', 'current_occupancy', 'devices']
    
    def get_current_occupancy(self, obj):
        return obj.get_current_occupancy()


class ParkingFacilitySerializer(serializers.ModelSerializer):
    zones = ParkingZoneSerializer(many=True, read_only=True)
    
    class Meta:
        model = ParkingFacility
        fields = ['id', 'name', 'location', 'total_slots', 'zones']


class ParkingTargetSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    
    class Meta:
        model = ParkingTarget
        fields = ['id', 'zone_name', 'daily_target_usage_count', 'target_occupancy_percentage']
