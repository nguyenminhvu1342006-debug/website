from datetime import timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from .models import Appointment, MedicalRecord, Patient, Prescription
from .management.commands.seed_data import DEMO_PASSWORD


@override_settings(DEBUG=False, ALLOW_DEMO_SEED=True)
class DockerDemoSeedTests(TestCase):
    def seed(self):
        call_command('seed_data', include_receptionist=True, include_admin=True,
                     include_scenarios=True, stdout=StringIO())

    def test_fresh_database_has_all_roles_and_visits(self):
        self.seed()
        self.assertEqual(User.objects.count(), 9)
        self.assertEqual(Patient.objects.count(), 3)
        admin = User.objects.get(username='demo_admin')
        self.assertTrue(admin.is_staff and admin.is_superuser)
        for user in User.objects.all():
            self.assertTrue(user.check_password(DEMO_PASSWORD))
        self.assertEqual(Appointment.objects.count(), 6)
        self.assertEqual(set(Appointment.objects.values_list('status', flat=True)),
                         {'Confirmed', 'Checked-in', 'Completed', 'Cancelled', 'No-show'})
        self.assertEqual(MedicalRecord.objects.count(), 1)
        self.assertEqual(Prescription.objects.count(), 1)
        self.assertTrue(Appointment.objects.filter(patient__username='demo_patient',
            status='Confirmed', date__gt=timezone.localdate()).exists())

    def test_rerun_preserves_password_status_dates_and_deleted_visits(self):
        self.seed()
        admin = User.objects.get(username='demo_admin')
        admin.set_password('OwnPassword!2026')
        admin.save()
        visit = Appointment.objects.get(patient__username='demo_patient', status='Confirmed')
        visit.status = 'Cancelled'
        visit.save()
        dates = list(Appointment.objects.order_by('id').values_list('date', flat=True))
        self.seed()
        admin.refresh_from_db()
        self.assertTrue(admin.check_password('OwnPassword!2026'))
        visit.refresh_from_db()
        self.assertEqual(visit.status, 'Cancelled')
        self.assertEqual(list(Appointment.objects.order_by('id').values_list('date', flat=True)), dates)
        Appointment.objects.all().delete()
        self.seed()
        self.assertFalse(Appointment.objects.exists())

    def test_does_not_elevate_existing_admin_name(self):
        User.objects.create_user('demo_admin', password='OwnPassword!2026')
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(User.objects.count(), 1)
        self.assertFalse(User.objects.get().is_superuser)

    def test_sample_checkin_date_tracks_initialization_time(self):
        from unittest.mock import patch
        now = timezone.localtime().replace(hour=18, minute=0, second=0, microsecond=0)
        with patch('django.utils.timezone.now', return_value=now):
            self.seed()
        appointment = Appointment.objects.get(patient__username='demo_checkin')
        self.assertEqual(appointment.date, now.date() + timedelta(days=1))

    def test_existing_slot_conflict_rolls_back_entire_demo_extension(self):
        call_command('seed_data', stdout=StringIO())
        patient = User.objects.get(username='demo_patient')
        doctor = User.objects.get(username='dr.jane').doctor_profile
        Appointment.objects.create(patient=patient, doctor=doctor,
            date=timezone.localdate() + timedelta(days=1), time='09:00', status='Confirmed')
        with self.assertRaises(CommandError):
            self.seed()
        self.assertEqual(User.objects.count(), 5)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertFalse(User.objects.filter(username='demo_admin').exists())

    @override_settings(ALLOW_DEMO_SEED=False)
    def test_explicit_optin_required_without_debug(self):
        with self.assertRaises(CommandError):
            self.seed()
        self.assertFalse(User.objects.exists())
