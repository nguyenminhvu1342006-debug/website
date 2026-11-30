from datetime import datetime, timedelta
from unittest.mock import patch

from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Appointment, Doctor, MedicalRecord, Notification, Prescription


class ExaminationStartTimeTests(TestCase):
    def setUp(self):
        self.start = timezone.make_aware(datetime(2030, 5, 1, 14, 0))
        self.patient = User.objects.create_user('time_patient')
        self.doctor_user = User.objects.create_user('time_doctor')
        doctor = Doctor.objects.create(user=self.doctor_user, full_name='Doctor')
        self.reception = User.objects.create_user('time_reception')
        self.reception.groups.add(Group.objects.create(name='Receptionist'))
        self.appointment = Appointment.objects.create(patient=self.patient, doctor=doctor,
            date=self.start.date(), time='14:00', status='Confirmed')
        self.client = APIClient()
        self.url = f'/api/doctor/appointments/{self.appointment.pk}/examine/'

    def test_early_checkin_allowed_but_exam_before_start_rejected(self):
        with patch('django.utils.timezone.now', return_value=self.start - timedelta(minutes=15)):
            self.client.force_authenticate(self.reception)
            self.assertEqual(self.client.post(f'/api/reception/appointments/{self.appointment.pk}/',
                                             {'action': 'check-in'}).status_code, 200)
            notification_count = Notification.objects.count()
            self.client.force_authenticate(self.doctor_user)
            response = self.client.post(self.url, {'diagnosis': 'Early attempt'})
        self.assertEqual(response.status_code, 400)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, 'Checked-in')
        self.assertFalse(MedicalRecord.objects.exists())
        self.assertFalse(Prescription.objects.exists())
        self.assertEqual(Notification.objects.count(), notification_count)

    def test_exact_start_allowed_and_api_exposes_timezone(self):
        self.appointment.status = 'Checked-in'
        self.appointment.save()
        self.client.force_authenticate(self.doctor_user)
        with patch('django.utils.timezone.now', return_value=self.start):
            response = self.client.get('/api/doctor/appointments/', {'date': self.start.date().isoformat()})
            self.assertEqual(response.data[0]['starts_at'], self.start.isoformat())
            self.assertEqual(self.client.post(self.url, {'diagnosis': 'On time'}).status_code, 201)

    def test_one_second_before_start_is_rejected(self):
        self.appointment.status = 'Checked-in'
        self.appointment.save()
        self.client.force_authenticate(self.doctor_user)
        with patch('django.utils.timezone.now', return_value=self.start - timedelta(seconds=1)):
            self.assertEqual(self.client.post(self.url, {'diagnosis': 'Too early'}).status_code, 400)

    def test_checked_in_patient_can_be_examined_after_slot_ends(self):
        self.appointment.status = 'Checked-in'
        self.appointment.save()
        self.client.force_authenticate(self.doctor_user)
        with patch('django.utils.timezone.now', return_value=self.start + timedelta(hours=1)):
            self.assertEqual(self.client.post(self.url, {'diagnosis': 'Waiting patient'}).status_code, 201)
