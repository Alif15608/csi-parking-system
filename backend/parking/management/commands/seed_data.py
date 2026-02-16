from django.core.management.base import BaseCommand
from django.utils import timezone
from parking.models import ParkingFacility, ParkingZone, Device, ParkingTarget
import random


class Command(BaseCommand):
    help = 'Seed the database with initial parking data'

    def handle(self, *args, **options):
        # Create Facility
        facility, created = ParkingFacility.objects.get_or_create(
            name='Downtown Parking Complex',
            defaults={
                'location': '123 Main Street',
                'total_slots': 200,
            }
        )
        
        if created:
            self.stdout.write(f'Created facility: {facility.name}')
        else:
            self.stdout.write(f'Facility already exists: {facility.name}')

        # Create Zones
        zones_data = [
            {'name': 'Basement-1', 'total_slots': 50},
            {'name': 'Basement-2', 'total_slots': 50},
            {'name': 'Outdoor', 'total_slots': 60},
            {'name': 'VIP', 'total_slots': 40},
        ]

        zones = []
        for zone_data in zones_data:
            zone, created = ParkingZone.objects.get_or_create(
                facility=facility,
                name=zone_data['name'],
                defaults={'total_slots': zone_data['total_slots']}
            )
            zones.append(zone)
            if created:
                self.stdout.write(f'  Created zone: {zone.name}')

        # Create Devices for each zone
        device_count = 0
        for zone in zones:
            # Create targets for zones
            ParkingTarget.objects.get_or_create(
                zone=zone,
                defaults={
                    'daily_target_usage_count': 100,
                    'target_occupancy_percentage': 70.0,
                }
            )

            # Create devices
            for i in range(zone.total_slots):
                device_code = f'PARK-{zone.name.replace("-", "")}-S{i+1:03d}'
                device, created = Device.objects.get_or_create(
                    device_code=device_code,
                    defaults={
                        'zone': zone,
                        'slot_number': str(i + 1),
                        'is_active': True,
                        'last_seen': timezone.now(),
                    }
                )
                if created:
                    device_count += 1

        self.stdout.write(f'Created {device_count} devices')
        self.stdout.write(self.style.SUCCESS('Successfully seeded the database'))
