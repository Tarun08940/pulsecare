from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.shortcuts import get_object_or_404
from core.models import User, EmergencyReport, Ambulance, Assignment, LocationLog
from dispatch.services import dispatch_ambulance
from .serializers import (
    UserSerializer, LoginSerializer, EmergencyReportSerializer,
    ReportEmergencySerializer, AmbulanceSerializer, AssignmentSerializer,
    LocationUpdateSerializer, AssignmentStatusUpdateSerializer
)
from .permissions import IsPatient, IsAmbulanceDriver, IsHospitalAdmin


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReportEmergencyView(APIView):
    permission_classes = [IsPatient]

    def post(self, request):
        serializer = ReportEmergencySerializer(data=request.data)
        if serializer.is_valid():
            emergency = serializer.save(patient=request.user)
            try:
                assignment = dispatch_ambulance(emergency)
                return Response({
                    'emergency': EmergencyReportSerializer(emergency).data,
                    'assignment': AssignmentSerializer(assignment).data
                }, status=status.HTTP_201_CREATED)
            except ValueError as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyEmergenciesView(generics.ListAPIView):
    serializer_class = EmergencyReportSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return EmergencyReport.objects.filter(patient=self.request.user)


class UpdateLocationView(APIView):
    permission_classes = [IsAmbulanceDriver]

    def post(self, request):
        serializer = LocationUpdateSerializer(data=request.data)
        if serializer.is_valid():
            ambulance = get_object_or_404(Ambulance, driver=request.user)
            ambulance.current_lat = serializer.validated_data['latitude']
            ambulance.current_lng = serializer.validated_data['longitude']
            ambulance.save()

            # Log location
            LocationLog.objects.create(
                ambulance=ambulance,
                latitude=serializer.validated_data['latitude'],
                longitude=serializer.validated_data['longitude']
            )

            return Response({'status': 'Location updated'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyAssignmentsView(generics.ListAPIView):
    serializer_class = AssignmentSerializer
    permission_classes = [IsAmbulanceDriver]

    def get_queryset(self):
        ambulance = get_object_or_404(Ambulance, driver=self.request.user)
        return Assignment.objects.filter(ambulance=ambulance)


class UpdateAssignmentStatusView(APIView):
    permission_classes = [IsAmbulanceDriver]

    def post(self, request, pk):
        serializer = AssignmentStatusUpdateSerializer(data=request.data)
        if serializer.is_valid():
            assignment = get_object_or_404(
                Assignment,
                pk=pk,
                ambulance__driver=request.user
            )
            assignment.status = serializer.validated_data['status']
            assignment.save()

            # If completed, update ambulance to available and emergency to completed
            if assignment.status == 'completed':
                assignment.ambulance.status = 'available'
                assignment.ambulance.save()
                assignment.emergency.status = 'completed'
                assignment.emergency.save()

            return Response({'status': 'Assignment updated'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class HospitalEmergenciesView(generics.ListAPIView):
    serializer_class = EmergencyReportSerializer
    permission_classes = [IsHospitalAdmin]
    queryset = EmergencyReport.objects.all()


class HospitalAssignmentsView(generics.ListAPIView):
    serializer_class = AssignmentSerializer
    permission_classes = [IsHospitalAdmin]
    queryset = Assignment.objects.all()
