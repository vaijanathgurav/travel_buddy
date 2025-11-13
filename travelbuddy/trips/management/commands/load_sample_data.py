import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Load sample data from sample_data.json fixture'

    def handle(self, *args, **options):
        fixture_path = Path(__file__).parent.parent.parent.parent / 'sample_data.json'
        
        if not fixture_path.exists():
            self.stdout.write(
                self.style.ERROR(f'Fixture file not found: {fixture_path}')
            )
            return

        self.stdout.write('Loading sample data...')
        try:
            call_command('loaddata', str(fixture_path), verbosity=0)
            self.stdout.write(
                self.style.SUCCESS('Successfully loaded sample data!')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error loading data: {e}')
            )

