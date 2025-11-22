from django.contrib import admin
from .models import User, Hospital, Ambulance, EmergencyReport, Assignment, LocationLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'role', 'is_active', 'date_joined')
    search_fields = ('username', 'email')
    list_filter = ('role', 'is_active')


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'location_lat', 'location_lng')
    search_fields = ('name', 'address')
    list_filter = ('name',)


@admin.register(Ambulance)
class AmbulanceAdmin(admin.ModelAdmin):
    list_display = ('driver', 'status', 'current_lat', 'current_lng')
    search_fields = ('driver__username',)
    list_filter = ('status',)


@admin.register(EmergencyReport)
class EmergencyReportAdmin(admin.ModelAdmin):
    list_display = ('patient', 'description', 'status', 'location_lat', 'location_lng', 'created_at')
    search_fields = ('patient__username', 'description')
    list_filter = ('status', 'created_at')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('ambulance', 'emergency', 'status', 'eta_minutes', 'assigned_at')
    search_fields = ('ambulance__driver__username', 'emergency__patient__username')
    list_filter = ('status', 'assigned_at')


@admin.register(LocationLog)
class LocationLogAdmin(admin.ModelAdmin):
    list_display = ('ambulance', 'latitude', 'longitude', 'timestamp')
    search_fields = ('ambulance__driver__username',)
    list_filter = ('timestamp',)
