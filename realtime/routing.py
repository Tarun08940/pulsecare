from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/emergencies/$', consumers.EmergencyConsumer.as_asgi()),
    re_path(r'ws/hospital/(?P<hospital_id>\d+)/$', consumers.HospitalConsumer.as_asgi()),
    re_path(r'ws/ambulance/(?P<ambulance_id>\d+)/$', consumers.AmbulanceConsumer.as_asgi()),
]