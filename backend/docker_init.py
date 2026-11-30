"""One-shot Compose job: migrate, seed demo data, collect admin assets."""
import os
import django
from django.core.management import call_command

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.docker_settings')
django.setup()
call_command('migrate', interactive=False)
call_command('seed_data', include_receptionist=True, include_admin=True, include_scenarios=True)
call_command('collectstatic', interactive=False, verbosity=0)
