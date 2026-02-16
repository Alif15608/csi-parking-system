# from django.db import models
# from django.utils import timezone
# from django.db.models import Q
# import json

# # Facility and Zone Models
# class ParkingFacility(models.Model):
#     name = models.CharField(max_length=255, unique=True)
#     location = models.CharField(max_length=255)
#     total_slots = models.IntegerField(default=0)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         ordering = ['-created_at']
    
#     def __str__(self):
#         return self.name


# class ParkingZone(models.Model):
#     facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='zones')
#     name = models.CharField(max_length=255)
#     total_slots = models.IntegerField()
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         unique_together = ('facility', 'name')
#         ordering = ['name']
    
#     def __str__(self):
#         return f"{self.facility.name} - {self.name}"
    
#     def get_current_occupancy(self):
#         """Get current occupancy count for this zone"""
#         latest_logs = ParkingLog.objects.filter(
#             device__zone=self
#         ).values('device').distinct()
        
#         occupied_count = 0
#         for device_id in latest_logs.values_list('device_id', flat=True):
#             latest = ParkingLog.objects.filter(device_id=device_id).latest('timestamp')
#             if latest.is_occupied:
#                 occupied_count += 1
#         return occupied_count


# class Device(models.Model):
#     device_code = models.CharField(max_length=100, unique=True, primary_key=True)
#     zone = models.ForeignKey(ParkingZone, on_delete=models.CASCADE, related_name='devices')
#     slot_number = models.CharField(max_length=50)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     last_seen = models.DateTimeField(default=timezone.now)
    
#     class Meta:
#         ordering = ['device_code']
    
#     def __str__(self):
#         return self.device_code
    
#     def get_health_score(self):
#         """Calculate device health score (0-100)"""
#         from django.utils import timezone
#         from datetime import timedelta
        
#         now = timezone.now()
#         one_day_ago = now - timedelta(hours=24)
        
#         # Check last telemetry time
#         last_telemetry = Telemetry.objects.filter(device=self).latest('timestamp')
#         if not last_telemetry:
#             return 0
        
#         time_diff = (now - last_telemetry.timestamp).total_seconds() / 60
        
#         # Score decreases with time since last data
#         if time_diff < 2:
#             telemetry_score = 100
#         elif time_diff < 10:
#             telemetry_score = 80
#         elif time_diff < 30:
#             telemetry_score = 50
#         else:
#             telemetry_score = 0
        
#         # Check for alerts in last 24 hours
#         alert_count = Alert.objects.filter(device=self, created_at__gte=one_day_ago).count()
#         alert_score = max(0, 100 - (alert_count * 10))
        
#         # Average health score
#         health_score = (telemetry_score + alert_score) / 2
#         return int(health_score)


# # Telemetry Data Model
# class Telemetry(models.Model):
#     device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='telemetries')
#     voltage = models.FloatField()
#     current = models.FloatField()
#     power_factor = models.FloatField()
#     timestamp = models.DateTimeField(db_index=True)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         unique_together = ('device', 'timestamp')
#         ordering = ['-timestamp']
#         indexes = [
#             models.Index(fields=['device', '-timestamp']),
#             models.Index(fields=['timestamp']),
#         ]
    
#     def __str__(self):
#         return f"{self.device.device_code} - {self.timestamp}"


# # Parking Occupancy Log Model
# class ParkingLog(models.Model):
#     device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='parking_logs')
#     is_occupied = models.BooleanField()
#     timestamp = models.DateTimeField(db_index=True)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         ordering = ['-timestamp']
#         indexes = [
#             models.Index(fields=['device', '-timestamp']),
#             models.Index(fields=['timestamp']),
#         ]
    
#     def __str__(self):
#         return f"{self.device.device_code} - {'Occupied' if self.is_occupied else 'Free'} @ {self.timestamp}"


# # Alert Model with Severity Levels
# class Alert(models.Model):
#     SEVERITY_CHOICES = [
#         ('INFO', 'Info'),
#         ('WARNING', 'Warning'),
#         ('CRITICAL', 'Critical'),
#     ]
    
#     ALERT_TYPE_CHOICES = [
#         ('DEVICE_OFFLINE', 'Device Offline'),
#         ('HIGH_POWER', 'High Power Usage'),
#         ('INVALID_DATA', 'Invalid Data'),
#         ('DATA_ANOMALY', 'Data Anomaly'),
#     ]
    
#     device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='alerts')
#     alert_type = models.CharField(max_length=50, choices=ALERT_TYPE_CHOICES)
#     severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='WARNING')
#     message = models.TextField()
#     is_acknowledged = models.BooleanField(default=False)
#     timestamp = models.DateTimeField(default=timezone.now)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         ordering = ['-created_at']
#         indexes = [
#             models.Index(fields=['device', '-created_at']),
#             models.Index(fields=['severity', '-created_at']),
#         ]
    
#     def __str__(self):
#         return f"{self.device.device_code} - {self.alert_type} ({self.severity})"


# # Parking Target Model
# class ParkingTarget(models.Model):
#     zone = models.OneToOneField(ParkingZone, on_delete=models.CASCADE, related_name='target')
#     daily_target_usage_count = models.IntegerField(default=100)
#     target_occupancy_percentage = models.FloatField(default=70.0)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
    
#     class Meta:
#         ordering = ['zone']
    
#     def __str__(self):
#         return f"Target for {self.zone.name}"


from django.db import models
from django.utils import timezone
from django.db.models import Q
import json

# Facility and Zone Models
class ParkingFacility(models.Model):
    name = models.CharField(max_length=255, unique=True)
    location = models.CharField(max_length=255)
    total_slots = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ParkingZone(models.Model):
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='zones')
    name = models.CharField(max_length=255)
    total_slots = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('facility', 'name')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.facility.name} - {self.name}"
    
    def get_current_occupancy(self):
        """Get current occupancy count for this zone"""
        latest_logs = ParkingLog.objects.filter(
            device__zone=self
        ).values('device').distinct()
        
        occupied_count = 0
        for device_id in latest_logs.values_list('device_id', flat=True):
            try:
                latest = ParkingLog.objects.filter(device_id=device_id).latest('timestamp')
                if latest.is_occupied:
                    occupied_count += 1
            except ParkingLog.DoesNotExist:
                continue
        return occupied_count


class Device(models.Model):
    device_code = models.CharField(max_length=100, unique=True, primary_key=True)
    zone = models.ForeignKey(ParkingZone, on_delete=models.CASCADE, related_name='devices')
    slot_number = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['device_code']
    
    def __str__(self):
        return self.device_code
    
    def get_health_score(self):
        """Calculate device health score (0-100)"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        one_day_ago = now - timedelta(hours=24)
        
        # Check last telemetry time - handle case when no telemetry exists
        try:
            last_telemetry = Telemetry.objects.filter(device=self).latest('timestamp')
            time_diff = (now - last_telemetry.timestamp).total_seconds() / 60
            
            # Score decreases with time since last data
            if time_diff < 2:
                telemetry_score = 100
            elif time_diff < 10:
                telemetry_score = 80
            elif time_diff < 30:
                telemetry_score = 50
            else:
                telemetry_score = 0
        except Telemetry.DoesNotExist:
            # No telemetry data available
            telemetry_score = 0
        
        # Check for alerts in last 24 hours
        alert_count = Alert.objects.filter(device=self, created_at__gte=one_day_ago).count()
        alert_score = max(0, 100 - (alert_count * 10))
        
        # Average health score
        health_score = (telemetry_score + alert_score) / 2
        return int(health_score)


# Telemetry Data Model
class Telemetry(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='telemetries')
    voltage = models.FloatField()
    current = models.FloatField()
    power_factor = models.FloatField()
    timestamp = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('device', 'timestamp')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['device', '-timestamp']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code} - {self.timestamp}"


# Parking Occupancy Log Model
class ParkingLog(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='parking_logs')
    is_occupied = models.BooleanField()
    timestamp = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['device', '-timestamp']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code} - {'Occupied' if self.is_occupied else 'Free'} @ {self.timestamp}"


# Alert Model with Severity Levels
class Alert(models.Model):
    SEVERITY_CHOICES = [
        ('INFO', 'Info'),
        ('WARNING', 'Warning'),
        ('CRITICAL', 'Critical'),
    ]
    
    ALERT_TYPE_CHOICES = [
        ('DEVICE_OFFLINE', 'Device Offline'),
        ('HIGH_POWER', 'High Power Usage'),
        ('INVALID_DATA', 'Invalid Data'),
        ('DATA_ANOMALY', 'Data Anomaly'),
    ]
    
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=50, choices=ALERT_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='WARNING')
    message = models.TextField()
    is_acknowledged = models.BooleanField(default=False)
    timestamp = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['device', '-created_at']),
            models.Index(fields=['severity', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code} - {self.alert_type} ({self.severity})"


# Parking Target Model
class ParkingTarget(models.Model):
    zone = models.OneToOneField(ParkingZone, on_delete=models.CASCADE, related_name='target')
    daily_target_usage_count = models.IntegerField(default=100)
    target_occupancy_percentage = models.FloatField(default=70.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['zone']
    
    def __str__(self):
        return f"Target for {self.zone.name}"
