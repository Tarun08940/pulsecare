import json
from channels.generic.websocket import AsyncWebsocketConsumer


class EmergencyConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add('emergencies', self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard('emergencies', self.channel_name)

    async def emergency_created(self, event):
        await self.send(text_data=json.dumps(event['data']))

    async def emergency_assigned(self, event):
        await self.send(text_data=json.dumps(event['data']))


class HospitalConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.hospital_id = self.scope['url_route']['kwargs']['hospital_id']
        self.group_name = f'hospital_{self.hospital_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def emergency_created(self, event):
        await self.send(text_data=json.dumps(event['data']))

    async def emergency_assigned(self, event):
        await self.send(text_data=json.dumps(event['data']))

    async def assignment_status_changed(self, event):
        await self.send(text_data=json.dumps(event['data']))


class AmbulanceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.ambulance_id = self.scope['url_route']['kwargs']['ambulance_id']
        self.group_name = f'ambulance_{self.ambulance_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def ambulance_location_update(self, event):
        await self.send(text_data=json.dumps(event['data']))

    async def assignment_status_changed(self, event):
        await self.send(text_data=json.dumps(event['data']))