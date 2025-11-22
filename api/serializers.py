from rest_framework import serializers
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from core.models import User, EmergencyReport, Ambulance, Assignment, LocationLog


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'role')

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')
        user = authenticate(username=username, password=password)
        if user and user.is_active:
            refresh = RefreshToken.for_user(user)
            return {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }
        raise serializers.ValidationError("Invalid credentials")


class EmergencyReportSerializer(serializers.ModelSerializer):
    patient = UserSerializer(read_only=True)

    class Meta:
        model = EmergencyReport
        fields = ('id', 'patient', 'description', 'location_lat', 'location_lng', 'status', 'created_at')
        read_only_fields = ('status', 'created_at')


class ReportEmergencySerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyReport
        fields = ('description', 'location_lat', 'location_lng')


class AmbulanceSerializer(serializers.ModelSerializer):
    driver = UserSerializer(read_only=True)

    class Meta:
        model = Ambulance
        fields = ('id', 'driver', 'status', 'current_lat', 'current_lng')


class AssignmentSerializer(serializers.ModelSerializer):
    ambulance = AmbulanceSerializer(read_only=True)
    emergency = EmergencyReportSerializer(read_only=True)

    class Meta:
        model = Assignment
        fields = ('id', 'ambulance', 'emergency', 'eta_minutes', 'status', 'assigned_at')


class LocationUpdateSerializer(serializers.Serializer):
    latitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6)


class AssignmentStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Assignment.STATUS_CHOICES)