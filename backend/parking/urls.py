from django.urls import path, include
from rest_framework.routers import DefaultRouter
from parking import views

router = DefaultRouter()
router.register(r'telemetry', views.TelemetryViewSet, basename='telemetry')
router.register(r'parking-log', views.ParkingLogViewSet, basename='parking-log')
router.register(r'alerts', views.AlertViewSet, basename='alert')
router.register(r'devices', views.DeviceViewSet, basename='device')
router.register(r'zones', views.ParkingZoneViewSet, basename='zone')
router.register(r'facilities', views.ParkingFacilityViewSet, basename='facility')
router.register(r'dashboard', views.DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
    path('telemetry/', views.TelemetryViewSet.as_view({'post': 'create_telemetry'}), name='telemetry-create'),
    path('telemetry/bulk/', views.TelemetryViewSet.as_view({'post': 'bulk_create'}), name='telemetry-bulk'),
    path('parking-log/', views.ParkingLogViewSet.as_view({'post': 'create_log'}), name='parking-log-create'),
]
