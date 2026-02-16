from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
from django.db.models import Count, Q, Avg
from datetime import datetime, timedelta
from parking.models import (
    ParkingFacility, ParkingZone, Device, Telemetry,
    ParkingLog, Alert, ParkingTarget
)
from parking.serializers import (
    TelemetrySerializer, TelemetryInputSerializer, BulkTelemetryInputSerializer,
    ParkingLogSerializer, ParkingLogInputSerializer, AlertSerializer,
    DeviceSerializer, ParkingZoneSerializer, ParkingFacilitySerializer,
    ParkingTargetSerializer
)
from parking.utils import (
    check_device_health, check_power_anomalies, check_data_anomalies,
    update_last_seen, get_hourly_usage, get_zone_efficiency,
    get_current_occupancy_by_zone, acknowledge_alert
)
import logging

logger = logging.getLogger(__name__)


class TelemetryViewSet(viewsets.ModelViewSet):
    queryset = Telemetry.objects.all()
    serializer_class = TelemetrySerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def create_telemetry(self, request):
        """
        POST /api/telemetry/
        Create a single telemetry record
        """
        serializer = TelemetryInputSerializer(data=request.data)
        
        if serializer.is_valid():
            device_code = serializer.validated_data['device_code']
            device = Device.objects.get(device_code=device_code)
            
            try:
                telemetry = Telemetry.objects.create(
                    device=device,
                    voltage=serializer.validated_data['voltage'],
                    current=serializer.validated_data['current'],
                    power_factor=serializer.validated_data['power_factor'],
                    timestamp=serializer.validated_data['timestamp']
                )
                
                # Update device last_seen
                update_last_seen(device_code)
                
                # Run health checks
                check_device_health()
                check_power_anomalies()
                check_data_anomalies()
                
                return Response(
                    TelemetrySerializer(telemetry).data,
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                logger.error(f"Error creating telemetry: {str(e)}")
                return Response(
                    {'error': f'Could not create telemetry: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def bulk_create(self, request):
        """
        POST /api/telemetry/bulk/
        Create multiple telemetry records at once
        """
        serializer = BulkTelemetryInputSerializer(data=request.data)
        
        if serializer.is_valid():
            telemetries = []
            errors = []
            
            for tel_data in serializer.validated_data['telemetries']:
                try:
                    device = Device.objects.get(device_code=tel_data['device_code'])
                    
                    telemetry, created = Telemetry.objects.get_or_create(
                        device=device,
                        timestamp=tel_data['timestamp'],
                        defaults={
                            'voltage': tel_data['voltage'],
                            'current': tel_data['current'],
                            'power_factor': tel_data['power_factor']
                        }
                    )
                    
                    if created:
                        telemetries.append(telemetry)
                        update_last_seen(tel_data['device_code'])
                
                except Device.DoesNotExist:
                    errors.append(f"Device {tel_data['device_code']} not found")
                except Exception as e:
                    errors.append(f"Error with {tel_data['device_code']}: {str(e)}")
            
            # Run health checks once
            check_device_health()
            check_power_anomalies()
            check_data_anomalies()
            
            return Response({
                'created': len(telemetries),
                'errors': errors,
                'data': TelemetrySerializer(telemetries, many=True).data
            }, status=status.HTTP_201_CREATED if not errors else status.HTTP_207_MULTI_STATUS)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ParkingLogViewSet(viewsets.ModelViewSet):
    queryset = ParkingLog.objects.all()
    serializer_class = ParkingLogSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def create_log(self, request):
        """
        POST /api/parking-log/
        Create a parking occupancy log
        """
        serializer = ParkingLogInputSerializer(data=request.data)
        
        if serializer.is_valid():
            device_code = serializer.validated_data['device_code']
            device = Device.objects.get(device_code=device_code)
            
            try:
                parking_log, created = ParkingLog.objects.get_or_create(
                    device=device,
                    timestamp=serializer.validated_data['timestamp'],
                    defaults={
                        'is_occupied': serializer.validated_data['is_occupied']
                    }
                )
                
                update_last_seen(device_code)
                
                return Response(
                    ParkingLogSerializer(parking_log).data,
                    status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
                )
            except Exception as e:
                logger.error(f"Error creating parking log: {str(e)}")
                return Response(
                    {'error': f'Could not create parking log: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [AllowAny]
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def active_alerts(self, request):
        """Get active (unacknowledged) alerts"""
        alerts = Alert.objects.filter(is_acknowledged=False).order_by('-created_at')
        serializer = AlertSerializer(alerts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def acknowledge(self, request, pk=None):
        """Mark an alert as acknowledged"""
        alert = self.get_object()
        alert.is_acknowledged = True
        alert.save()
        return Response(AlertSerializer(alert).data)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def by_severity(self, request):
        """Get alerts filtered by severity"""
        severity = request.query_params.get('severity', None)
        if severity:
            alerts = Alert.objects.filter(severity=severity).order_by('-created_at')
        else:
            alerts = Alert.objects.all().order_by('-created_at')
        serializer = AlertSerializer(alerts, many=True)
        return Response(serializer.data)


class DashboardViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def summary(self, request):
        """
        GET /api/dashboard/summary/?date=YYYY-MM-DD
        Get dashboard summary for a specific date
        """
        date_str = request.query_params.get('date', None)
        
        if date_str:
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response({'error': 'Invalid date format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            date = timezone.now().date()
        
        # Get facility (assuming single facility for now)
        facility = ParkingFacility.objects.first()
        if not facility:
            return Response({'error': 'No facility found'}, status=status.HTTP_404_NOT_FOUND)
        
        start_time = timezone.make_aware(datetime.combine(date, datetime.min.time()))
        end_time = timezone.make_aware(datetime.combine(date, datetime.max.time()))
        
        # Calculate metrics
        total_parking_events = ParkingLog.objects.filter(
            timestamp__gte=start_time,
            timestamp__lt=end_time
        ).count()
        
        current_occupancy = sum([
            zone.get_current_occupancy() for zone in facility.zones.all()
        ])
        
        total_slots = facility.total_slots
        
        active_devices = Device.objects.filter(
            is_active=True,
            telemetries__timestamp__gte=timezone.now() - timedelta(minutes=5)
        ).distinct().count()
        
        alerts_today = Alert.objects.filter(
            created_at__gte=start_time,
            created_at__lt=end_time
        ).count()
        
        critical_alerts = Alert.objects.filter(
            severity='CRITICAL',
            is_acknowledged=False
        ).count()
        
        # Zone efficiency
        zone_efficiency = {}
        for zone in facility.zones.all():
            efficiency = get_zone_efficiency(zone, date)
            if efficiency:
                zone_efficiency[zone.name] = efficiency
        
        # Occupancy by zone
        occupancy_by_zone = get_current_occupancy_by_zone(facility)
        
        summary = {
            'date': date,
            'facility': facility.name,
            'total_parking_events': total_parking_events,
            'current_occupancy': current_occupancy,
            'total_slots': total_slots,
            'occupancy_percentage': (current_occupancy / total_slots * 100) if total_slots > 0 else 0,
            'active_devices': active_devices,
            'total_devices': Device.objects.filter(is_active=True).count(),
            'alerts_today': alerts_today,
            'critical_alerts': critical_alerts,
            'zone_efficiency': zone_efficiency,
            'occupancy_by_zone': occupancy_by_zone
        }
        
        return Response(summary)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def hourly_usage(self, request):
        """Get hourly parking usage for a zone"""
        zone_name = request.query_params.get('zone', None)
        date_str = request.query_params.get('date', None)
        
        if not zone_name:
            return Response({'error': 'Zone parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if date_str:
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response({'error': 'Invalid date format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            date = timezone.now().date()
        
        try:
            zone = ParkingZone.objects.get(name=zone_name)
            hourly_data = get_hourly_usage(zone, date)
            return Response({
                'zone': zone_name,
                'date': date,
                'hourly_usage': hourly_data
            })
        except ParkingZone.DoesNotExist:
            return Response({'error': 'Zone not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def device_status(self, request):
        """Get status of all devices"""
        now = timezone.now()
        two_minutes_ago = now - timedelta(minutes=2)
        
        devices = Device.objects.filter(is_active=True)
        device_status = []
        
        for device in devices:
            latest_telemetry = device.telemetries.latest('timestamp') if device.telemetries.exists() else None
            
            if latest_telemetry and latest_telemetry.timestamp >= two_minutes_ago:
                status_val = 'OK'
            else:
                status_val = 'OFFLINE'
            
            # Check for active alerts
            active_alerts = device.alerts.filter(is_acknowledged=False).count()
            
            if active_alerts > 0:
                status_val = 'WARNING'
            
            device_status.append({
                'device_code': device.device_code,
                'zone': device.zone.name,
                'slot': device.slot_number,
                'status': status_val,
                'last_seen': device.last_seen,
                'health_score': device.get_health_score(),
                'active_alerts': active_alerts
            })
        
        return Response(device_status)


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [AllowAny]
    lookup_field = 'device_code'


class ParkingZoneViewSet(viewsets.ModelViewSet):
    queryset = ParkingZone.objects.all()
    serializer_class = ParkingZoneSerializer
    permission_classes = [AllowAny]


class ParkingFacilityViewSet(viewsets.ModelViewSet):
    queryset = ParkingFacility.objects.all()
    serializer_class = ParkingFacilitySerializer
    permission_classes = [AllowAny]
