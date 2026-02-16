from django.contrib import admin
from parking.models import (
    ParkingFacility, ParkingZone, Device, Telemetry,
    ParkingLog, Alert, ParkingTarget
)


@admin.register(ParkingFacility)
class ParkingFacilityAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'total_slots', 'created_at']
    search_fields = ['name', 'location']


@admin.register(ParkingZone)
class ParkingZoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'facility', 'total_slots', 'created_at']
    search_fields = ['name', 'facility__name']
    list_filter = ['facility']


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['device_code', 'zone', 'slot_number', 'is_active', 'last_seen']
    search_fields = ['device_code', 'zone__name']
    list_filter = ['is_active', 'zone']


@admin.register(Telemetry)
class TelemetryAdmin(admin.ModelAdmin):
    list_display = ['device', 'voltage', 'current', 'power_factor', 'timestamp']
    search_fields = ['device__device_code']
    list_filter = ['device', 'timestamp']
    readonly_fields = ['created_at']


@admin.register(ParkingLog)
class ParkingLogAdmin(admin.ModelAdmin):
    list_display = ['device', 'is_occupied', 'timestamp', 'created_at']
    search_fields = ['device__device_code']
    list_filter = ['is_occupied', 'device', 'timestamp']
    readonly_fields = ['created_at']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['device', 'alert_type', 'severity', 'is_acknowledged', 'created_at']
    search_fields = ['device__device_code', 'message']
    list_filter = ['severity', 'alert_type', 'is_acknowledged', 'created_at']
    readonly_fields = ['created_at']


@admin.register(ParkingTarget)
class ParkingTargetAdmin(admin.ModelAdmin):
    list_display = ['zone', 'daily_target_usage_count', 'target_occupancy_percentage', 'updated_at']
    search_fields = ['zone__name']
    list_filter = ['zone__facility']
