"""Create development data without overwriting existing profiles or passwords."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from datetime import datetime, time, timedelta

from clinic_api.models import Appointment, Doctor, MedicalRecord, Patient, Prescription, Specialty
from clinic_api.booking import SLOTS


DEMO_PASSWORD = 'ClinicDemo2026!'
DOCTORS = (
    ('dr.jane', 'Jane Doe', 'Ngoại khoa'),
    ('dr.marcus', 'Marcus Reed', 'Nội khoa'),
    ('dr.sofia', 'Sofia Kim', 'Ngoại khoa'),
    ('dr.tran', 'Trần', 'Nội khoa'),
)


class Command(BaseCommand):
    help = 'Create development specialties, doctors and a demo patient; preserve existing data.'

    def add_arguments(self, parser):
        parser.add_argument('--include-receptionist', action='store_true', help='Also create demo_reception for development.')
        parser.add_argument('--include-admin', action='store_true', help='Create demo_admin (demo only).')
        parser.add_argument('--include-scenarios', action='store_true', help='Create sample visits once; preserve later changes.')

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG and not getattr(settings, 'ALLOW_DEMO_SEED', False):
            raise CommandError('Demo data is only available when DEBUG=True.')

        User = get_user_model()
        created_users = []
        created_doctors = 0
        specialties = {
            name: Specialty.objects.get_or_create(name=name)[0]
            for name in ('Nội khoa', 'Ngoại khoa')
        }

        for username, full_name, specialty_name in DOCTORS:
            user = User.objects.filter(username=username).first()
            linked = Doctor.objects.filter(user=user).first() if user else None
            if linked:
                # The account is the stable identity, even if its profile was edited.
                if Patient.objects.filter(user=user).exists():
                    raise CommandError(f'{username} also has a patient profile; resolve manually.')
                continue

            matches = Doctor.objects.filter(
                full_name=full_name, specialization=specialties[specialty_name]
            )
            if matches.count() > 1:
                raise CommandError(f'Ambiguous doctor: {full_name}. No data was committed.')
            existing = matches.first()
            if existing:
                # Do not attach accounts or alter profiles that already exist.
                continue
            if user:
                raise CommandError(f'Account {username} exists without the expected doctor profile.')

            user = User(username=username, first_name=full_name)
            user.set_password(DEMO_PASSWORD)
            user.save()
            Doctor.objects.create(
                user=user, full_name=full_name, specialization=specialties[specialty_name]
            )
            created_users.append(username)
            created_doctors += 1

        patient_user = User.objects.filter(username='demo_patient').first()
        if patient_user:
            if (not Patient.objects.filter(user=patient_user).exists()
                    or Doctor.objects.filter(user=patient_user).exists()):
                raise CommandError('demo_patient exists without an unambiguous patient profile.')
        else:
            patient_user = User(username='demo_patient', first_name='Demo', last_name='Patient')
            patient_user.set_password(DEMO_PASSWORD)
            patient_user.save()
            Patient.objects.create(user=patient_user, full_name='Demo Patient')
            created_users.append('demo_patient')

        if options.get('include_receptionist'):
            receptionist = User.objects.filter(username='demo_reception').first()
            if receptionist:
                if not receptionist.groups.filter(name='Receptionist').exists():
                    raise CommandError('demo_reception already exists without the Receptionist role.')
            else:
                receptionist = User(username='demo_reception', first_name='Demo', last_name='Reception')
                receptionist.set_password(DEMO_PASSWORD)
                receptionist.save()
                group, _ = Group.objects.get_or_create(name='Receptionist')
                receptionist.groups.add(group)
                created_users.append('demo_reception')

        if options.get('include_admin'):
            admin = User.objects.filter(username='demo_admin').first()
            if admin:
                if not admin.is_staff or not admin.is_superuser:
                    raise CommandError('demo_admin already exists without admin rights; refusing to elevate it.')
            else:
                User.objects.create_superuser('demo_admin', 'admin@example.invalid', DEMO_PASSWORD)
                created_users.append('demo_admin')

        if options.get('include_scenarios'):
            self.seed_scenarios(User, patient_user, created_users)

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {created_doctors} doctors and {len(created_users)} accounts created. '
            'Existing data and passwords were preserved.'
        ))
        if created_users:
            self.stdout.write('New accounts: ' + ', '.join(created_users))
            self.stdout.write('Development password for new accounts: ' + DEMO_PASSWORD)

    def seed_scenarios(self, User, patient, created_users):
        # Creating this dedicated account and all visits in the outer transaction
        # marks the sample set as initialized. Never recreate deleted/edited visits.
        marker = User.objects.filter(username='demo_history').first()
        if marker:
            if not Patient.objects.filter(user=marker).exists() or Doctor.objects.filter(user=marker).exists():
                raise CommandError('demo_history collides with an existing non-patient account.')
            self.stdout.write('Sample visits already initialized; preserving dates and changes.')
            return
        if User.objects.filter(username='demo_checkin').exists():
            raise CommandError('demo_checkin already exists; refusing to reuse it for sample visits.')
        doctors = {}
        for username, _, _ in DOCTORS:
            doctor = Doctor.objects.filter(user__username=username, user__is_active=True).first()
            if not doctor:
                raise CommandError(f'Sample visits require the active linked doctor {username}.')
            doctors[username] = doctor
        if not patient.is_active:
            raise CommandError('Sample visits require an active demo_patient.')
        for username, name in [('demo_history', 'Demo Waiting Patient'), ('demo_checkin', 'Demo Check-in Patient')]:
            user = User.objects.create_user(username, password=DEMO_PASSWORD)
            Patient.objects.create(user=user, full_name=name, phone='0900000000')
            created_users.append(username)
        today = timezone.localdate()
        now = timezone.localtime()

        def visit(user, doctor, day, slot, status):
            # Protect existing appointments when this option is first added to an old DB.
            if status in ('Confirmed', 'Checked-in', 'Completed'):
                occupied = Appointment.objects.filter(date=day, time=slot,
                    status__in=['Confirmed', 'Checked-in', 'Completed'])
                if occupied.filter(doctor=doctor).exists() or occupied.filter(patient=user).exists():
                    raise CommandError('Sample slot conflicts with existing data; no seed changes committed.')
            return Appointment.objects.create(patient=user, doctor=doctor, date=day, time=slot, status=status)

        visit(patient, doctors['dr.jane'], today + timedelta(days=1), time(9), 'Confirmed')
        visit(User.objects.get(username='demo_history'), doctors['dr.jane'], today, time(9), 'Checked-in')
        # Keep a usable check-in sample during opening hours; otherwise use tomorrow.
        remaining = [slot for slot in SLOTS if timezone.make_aware(datetime.combine(today, slot)) > now + timedelta(minutes=5)]
        day, slot = (today, remaining[0]) if remaining else (today + timedelta(days=1), time(10))
        visit(User.objects.get(username='demo_checkin'), doctors['dr.marcus'], day, slot, 'Confirmed')
        completed = visit(patient, doctors['dr.marcus'], today - timedelta(days=1), time(14), 'Completed')
        record = MedicalRecord.objects.create(appointment=completed,
            diagnosis='Demo record - not a clinical diagnosis.', notes='Sample data for software demonstration only.')
        Prescription.objects.create(medical_record=record, medication_name='DEMO MEDICATION (not for use)',
                                    dosage='Demo only', instructions='Not a real prescription.')
        visit(patient, doctors['dr.sofia'], today - timedelta(days=1), time(10), 'Cancelled')
        visit(patient, doctors['dr.tran'], today - timedelta(days=1), time(11), 'No-show')
