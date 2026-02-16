from django.utils import timezone
from datetime import timedelta, datetime
from parking.models import Device, Telemetry, Alert, ParkingLog, ParkingTarget
from django.db.models import Count, Q, Avg
import logging

logger = logging.getLogger(__name__)

# Constants
DEVICE_OFFLINE_THRESHOLD = 2  # minutes
HIGH_POWER_THRESHOLD = 15.0  # amperes
POWER_FACTOR_MIN = 0.85


def check_device_health():
    """
    Background task to check device health and generate alerts
    """
    now = timezone.now()
    two_minutes_ago = now - timedelta(minutes=DEVICE_OFFLINE_THRESHOLD)
    
    devices = Device.objects.filter(is_active=True)
    
    for device in devices:
        # Get latest telemetry
        latest_telemetry = device.telemetries.latest('timestamp') if device.telemetries.exists() else None
        
        if not latest_telemetry or latest_telemetry.timestamp < two_minutes_ago:
            # Device is offline
            alert_type = 'DEVICE_OFFLINE'
            
            # Check if alert already exists in last 5 minutes
            existing_alert = Alert.objects.filter(
                device=device,
                alert_type=alert_type,
                severity='CRITICAL',
                created_at__gte=now - timedelta(minutes=5)
            ).exists()
            
            if not existing_alert:
                Alert.objects.create(
                    device=device,
                    alert_type=alert_type,
                    severity='CRITICAL',
                    message=f"Device {device.device_code} has not sent data for more than {DEVICE_OFFLINE_THRESHOLD} minutes"
                )
                logger.warning(f"Device offline alert created for {device.device_code}")


def check_power_anomalies():
    """
    Check for abnormal power usage
    """
    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)
    
    devices = Device.objects.filter(is_active=True)
    
    for device in devices:
        # Get average power usage in last hour
        avg_current = device.telemetries.filter(
            timestamp__gte=one_hour_ago
        ).aggregate(Avg('current'))['current__avg']
        
        if avg_current and avg_current > HIGH_POWER_THRESHOLD:
            alert_type = 'HIGH_POWER'
            
            # Prevent duplicate alerts
            existing_alert = Alert.objects.filter(
                device=device,
                alert_type=alert_type,
                created_at__gte=now - timedelta(minutes=30)
            ).exists()
            
            if not existing_alert:
                Alert.objects.create(
                    device=device,
                    alert_type=alert_type,
                    severity='WARNING',
                    message=f"High power usage detected: {avg_current:.2f}A (threshold: {HIGH_POWER_THRESHOLD}A)"
                )
                logger.warning(f"High power alert for {device.device_code}: {avg_current:.2f}A")


def check_data_anomalies():
    """
    Check for invalid data patterns
    """
    now = timezone.now()
    five_minutes_ago = now - timedelta(minutes=5)
    
    devices = Device.objects.filter(is_active=True)
    
    for device in devices:
        # Check power factor validity
        invalid_readings = device.telemetries.filter(
            timestamp__gte=five_minutes_ago,
            power_factor__lt=POWER_FACTOR_MIN
        ).count()
        
        if invalid_readings > 2:
            alert_type = 'INVALID_DATA'
            
            existing_alert = Alert.objects.filter(
                device=device,
                alert_type=alert_type,
                created_at__gte=now - timedelta(minutes=30)
            ).exists()
            
            if not existing_alert:
                Alert.objects.create(
                    device=device,
                    alert_type=alert_type,
                    severity='WARNING',
                    message=f"Invalid data patterns detected: {invalid_readings} readings with low power factor"
                )
                logger.warning(f"Invalid data alert for {device.device_code}")


def update_last_seen(device_code):
    """Update device's last_seen timestamp"""
    try:
        device = Device.objects.get(device_code=device_code)
        device.last_seen = timezone.now()
        device.save(update_fields=['last_seen'])
    except Device.DoesNotExist:
        pass


def get_hourly_usage(zone, date):
    """
    Calculate hourly parking usage for a zone on a specific date
    """
    start_time = timezone.make_aware(datetime.combine(date, datetime.min.time()))
    end_time = timezone.make_aware(datetime.combine(date, datetime.max.time()))
    
    hourly_data = {}
    
    for hour in range(24):
        hour_start = start_time + timedelta(hours=hour)
        hour_end = hour_start + timedelta(hours=1)
        
        # Count parking events in this hour
        events = ParkingLog.objects.filter(
            device__zone=zone,
            timestamp__gte=hour_start,
            timestamp__lt=hour_end,
            is_occupied=True
        ).count()
        
        hourly_data[f"{hour:02d}:00"] = events
    
    return hourly_data


def get_zone_efficiency(zone, date):
    """
    Calculate efficiency for a zone
    """
    target = zone.target if hasattr(zone, 'target') else None
    
    if not target:
        return None
    
    start_time = timezone.make_aware(datetime.combine(date, datetime.min.time()))
    end_time = timezone.make_aware(datetime.combine(date, datetime.max.time()))
    
    # Count actual usage
    actual_usage = ParkingLog.objects.filter(
        device__zone=zone,
        timestamp__gte=start_time,
        timestamp__lt=end_time,
        is_occupied=True
    ).count()
    
    target_usage = target.daily_target_usage_count
    efficiency = (actual_usage / target_usage * 100) if target_usage > 0 else 0
    
    return {
        'actual_usage': actual_usage,
        'target_usage': target_usage,
        'efficiency_percentage': round(efficiency, 2)
    }


def get_current_occupancy_by_zone(facility):
    """
    Get current occupancy count per zone
    """
    occupancy_data = {}
    
    for zone in facility.zones.all():
        occupancy_data[zone.name] = {
            'current': zone.get_current_occupancy(),
            'total': zone.total_slots,
            'percentage': (zone.get_current_occupancy() / zone.total_slots * 100) if zone.total_slots > 0 else 0
        }
    
    return occupancy_data


def acknowledge_alert(alert_id):
    """Mark an alert as acknowledged"""
    try:
        alert = Alert.objects.get(id=alert_id)
        alert.is_acknowledged = True
        alert.save()
        return True
    except Alert.DoesNotExist:
        return False
