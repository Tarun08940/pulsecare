import math
from django.db import transaction
from core.models import Ambulance, EmergencyReport, Assignment


def haversine_distance(lat1, lng1, lat2, lng2):
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)
    """
    # Convert decimal degrees to radians
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])

    # Haversine formula
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    R = 6371  # Radius of earth in kilometers
    return R * c


def dispatch_ambulance(emergency):
    """
    Find nearest available ambulance and create assignment
    """
    if hasattr(emergency, 'assignment'):
        raise ValueError("Emergency already assigned")

    # Get available ambulances with location
    available_ambulances = Ambulance.objects.filter(status='available').exclude(
        current_lat__isnull=True
    ).exclude(current_lng__isnull=True)

    if not available_ambulances:
        raise ValueError("No available ambulances with location data")

    # Calculate distances
    distances = []
    for ambulance in available_ambulances:
        distance = haversine_distance(
            emergency.location_lat, emergency.location_lng,
            ambulance.current_lat, ambulance.current_lng
        )
        distances.append((ambulance, distance))

    if not distances:
        raise ValueError("No ambulances with valid location")

    # Find nearest
    nearest_ambulance, min_distance = min(distances, key=lambda x: x[1])

    # Calculate ETA (assuming 50 km/h average speed)
    speed_kmh = 50
    eta_hours = min_distance / speed_kmh
    eta_minutes = int(eta_hours * 60)

    # Create assignment in transaction
    with transaction.atomic():
        assignment = Assignment.objects.create(
            ambulance=nearest_ambulance,
            emergency=emergency,
            eta_minutes=eta_minutes,
            status='created'
        )
        emergency.status = 'assigned'
        emergency.save()
        nearest_ambulance.status = 'busy'
        nearest_ambulance.save()

    return assignment