# timesheet/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from personnel.models import Employee
from .models import TimeRecord
from django.urls import reverse
from django.utils import timezone


class TimeRecordTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', password='password')
        self.employee = Employee.objects.create(user=self.user, start_date=timezone.now().date(),
                                                personal_id_number='123')

    def test_clock_in_out(self):
        """Prueba el flujo completo de fichaje."""
        self.client.login(username='testuser', password='password')

        # Fichar Entrada
        response = self.client.post(reverse('clock'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TimeRecord.objects.count(), 1)
        record = TimeRecord.objects.first()
        self.assertIsNotNone(record.clock_in)
        self.assertIsNone(record.clock_out)

        # Fichar Salida
        response = self.client.post(reverse('clock'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TimeRecord.objects.count(), 1)
        record.refresh_from_db()
        self.assertIsNotNone(record.clock_out)
