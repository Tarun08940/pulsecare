from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    ROLE_CHOICES = [
        ('patient', 'Patient'),
        ('hospital_admin', 'Hospital Admin'),
        ('ambulance_driver', 'Ambulance Driver'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient')

    def __str__(self):
        return self.username


class Hospital(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    location_lat = models.DecimalField(max_digits=9, decimal_places=6)
    location_lng = models.DecimalField(max_digits=9, decimal_places=6)

    def __str__(self):
        return self.name

    class Meta:
        indexes = [
            models.Index(fields=['location_lat', 'location_lng']),
        ]


class Ambulance(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('busy', 'Busy'),
        ('offline', 'Offline'),
    ]
    driver = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ambulance')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='offline')
    current_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    def __str__(self):
        return f"Ambulance {self.driver.username}"

    class Meta:
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['current_lat', 'current_lng']),
        ]


class EmergencyReport(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
    ]
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_reports')
    description = models.TextField()
    location_lat = models.DecimalField(max_digits=9, decimal_places=6)
    location_lng = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Emergency by {self.patient.username} at {self.created_at}"

    class Meta:
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
            models.Index(fields=['location_lat', 'location_lng']),
        ]


class Assignment(models.Model):
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('enroute', 'En Route'),
        ('arrived', 'Arrived'),
        ('completed', 'Completed'),
    ]
    ambulance = models.ForeignKey(Ambulance, on_delete=models.CASCADE, related_name='assignments')
    emergency = models.OneToOneField(EmergencyReport, on_delete=models.CASCADE, related_name='assignment')
    eta_minutes = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')
    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Assignment {self.ambulance} to {self.emergency}"

    class Meta:
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['assigned_at']),
        ]


class LocationLog(models.Model):
    ambulance = models.ForeignKey(Ambulance, on_delete=models.CASCADE, related_name='location_logs')
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Location {self.ambulance} at {self.timestamp}"

    class Meta:
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['latitude', 'longitude']),
        ]
