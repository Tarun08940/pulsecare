from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import Ambulance, EmergencyReport
from .services import dispatch_ambulance, haversine_distance

User = get_user_model()


class DispatchServiceTest(TestCase):
    def setUp(self):
        self.patient = User.objects.create_user(username='patient', password='pass', role='patient')
        self.driver = User.objects.create_user(username='driver', password='pass', role='ambulance_driver')
        self.ambulance = Ambulance.objects.create(
            driver=self.driver,
            status='available',
            current_lat=10.0,
            current_lng=20.0
        )

    def test_haversine_distance(self):
        distance = haversine_distance(10.0, 20.0, 10.1, 20.1)
        self.assertGreater(distance, 0)

    def test_dispatch_ambulance_success(self):
        emergency = EmergencyReport.objects.create(
            patient=self.patient,
            description='Test emergency',
            location_lat=10.0,
            location_lng=20.0
        )
        assignment = dispatch_ambulance(emergency)
        self.assertIsNotNone(assignment)
        self.assertEqual(assignment.emergency, emergency)
        self.assertEqual(assignment.ambulance, self.ambulance)
        emergency.refresh_from_db()
        self.assertEqual(emergency.status, 'assigned')
        self.ambulance.refresh_from_db()
        self.assertEqual(self.ambulance.status, 'busy')

    def test_dispatch_ambulance_no_ambulances(self):
        self.ambulance.status = 'busy'
        self.ambulance.save()
        emergency = EmergencyReport.objects.create(
            patient=self.patient,
            description='Test emergency',
            location_lat=10.0,
            location_lng=20.0
        )
        with self.assertRaises(ValueError):
            dispatch_ambulance(emergency)

    def test_dispatch_ambulance_already_assigned(self):
        emergency = EmergencyReport.objects.create(
            patient=self.patient,
            description='Test emergency',
            location_lat=10.0,
            location_lng=20.0
        )
        dispatch_ambulance(emergency)
        with self.assertRaises(ValueError):
            dispatch_ambulance(emergency)
