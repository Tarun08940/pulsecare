from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Patient
    path('report-emergency/', views.ReportEmergencyView.as_view(), name='report-emergency'),
    path('my-emergencies/', views.MyEmergenciesView.as_view(), name='my-emergencies'),

    # Ambulance
    path('update-location/', views.UpdateLocationView.as_view(), name='update-location'),
    path('my-assignments/', views.MyAssignmentsView.as_view(), name='my-assignments'),
    path('assignment/<int:pk>/update-status/', views.UpdateAssignmentStatusView.as_view(), name='update-assignment-status'),

    # Hospital
    path('hospital/emergencies/', views.HospitalEmergenciesView.as_view(), name='hospital-emergencies'),
    path('hospital/assignments/', views.HospitalAssignmentsView.as_view(), name='hospital-assignments'),
]