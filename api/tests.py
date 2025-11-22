from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import Ambulance, EmergencyReport
from .serializers import UserSerializer, EmergencyReportSerializer

User = get_user_model()


class SerializerTest(TestCase):
    def test_user_serializer(self):
        user = User(username='test', role='patient')
        serializer = UserSerializer(user)
        self.assertIn('username', serializer.data)

    def test_emergency_serializer(self):
        user = User.objects.create_user(username='patient', password='pass', role='patient')
        emergency = EmergencyReport.objects.create(
            patient=user,
            description='Test',
            location_lat=10.0,
            location_lng=20.0
        )
        serializer = EmergencyReportSerializer(emergency)
        self.assertIn('description', serializer.data)


class APITest(APITestCase):
    def setUp(self):
        self.patient = User.objects.create_user(username='patient', password='pass', role='patient')
        self.driver = User.objects.create_user(username='driver', password='pass', role='ambulance_driver')
        self.ambulance = Ambulance.objects.create(
            driver=self.driver,
            status='available',
            current_lat=10.0,
            current_lng=20.0
        )

    def test_register(self):
        data = {'username': 'newuser', 'password': 'pass', 'role': 'patient'}
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_report_emergency(self):
        self.client.force_authenticate(user=self.patient)
        data = {'description': 'Help', 'location_lat': 10.0, 'location_lng': 20.0}
        response = self.client.post('/api/report-emergency/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_my_emergencies(self):
        self.client.force_authenticate(user=self.patient)
        response = self.client.get('/api/my-emergencies/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
