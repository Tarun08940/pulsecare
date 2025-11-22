# PulseCare

An emergency medical dispatch system built with Django, Django REST Framework, and Django Channels.

## Features

- Patient emergency reporting
- Hospital monitoring
- Ambulance assignment and tracking
- Real-time updates via WebSockets
- JWT authentication
- Automatic nearest ambulance dispatch using Haversine distance

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. Create superuser:
   ```bash
   python manage.py createsuperuser
   ```

4. Run server:
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register user
- `POST /api/auth/login/` - Login
- `POST /api/auth/refresh/` - Refresh token

### Patient
- `POST /api/report-emergency/` - Report emergency
- `GET /api/my-emergencies/` - List user's emergencies

### Ambulance
- `POST /api/update-location/` - Update location
- `GET /api/my-assignments/` - List assignments
- `POST /api/assignment/{id}/update-status/` - Update assignment status

### Hospital
- `GET /api/hospital/emergencies/` - List all emergencies
- `GET /api/hospital/assignments/` - List all assignments

## WebSocket Endpoints

- `/ws/emergencies/` - Broadcast new emergencies
- `/ws/hospital/{hospital_id}/` - Hospital-specific updates
- `/ws/ambulance/{ambulance_id}/` - Ambulance-specific updates

## Models

- User (patient, hospital_admin, ambulance_driver)
- Hospital
- Ambulance
- EmergencyReport
- Assignment
- LocationLog

## Testing

Run tests:
```bash
python manage.py test