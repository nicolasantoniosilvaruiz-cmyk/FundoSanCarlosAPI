import os
import uuid
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from .api_agua import hash_token
from .models import DispositivoAgua, Estanque, Medicion


class RenderESP32Tests(TestCase):
    def setUp(self):
        self.environment = {
            'DEMO_ADMIN_PASSWORD': 'Montes-del-sur_971!',
            'DEMO_TRABAJADOR_PASSWORD': 'Cosecha-lago_842!',
            'ESP32_TOKEN': 'x' * 43,
        }

    def prepare(self):
        with patch.dict(os.environ, self.environment):
            output = StringIO()
            call_command('preparar_demo_publica', actualizar_claves=True, stdout=output)
            return output.getvalue()

    def test_device_repeatable_and_reading_uses_existing_capacity(self):
        tank = Estanque.objects.create(tipo='agua', nombre='Prototipo', capacidad_litros=1, umbral_pct=30)
        output = self.prepare()
        device = DispositivoAgua.objects.get(codigo='agua-esp32')
        self.prepare()
        self.assertEqual(DispositivoAgua.objects.count(), 1)
        self.assertEqual(device.token_hash, hash_token(self.environment['ESP32_TOKEN']))
        self.assertNotIn(self.environment['ESP32_TOKEN'], output)
        tank.refresh_from_db()
        self.assertEqual(tank.capacidad_litros, 1)
        reading_id = str(uuid.uuid4())
        response = self.client.post('/api/agua/mediciones/', {
            'id': reading_id, 'porcentaje': '73.20', 'tomada_en': timezone.now().isoformat(),
        }, content_type='application/json', HTTP_X_DISPOSITIVO='agua-esp32',
            HTTP_AUTHORIZATION='Bearer ' + self.environment['ESP32_TOKEN'])
        self.assertEqual(response.status_code, 201)
        reading = Medicion.objects.get(pk=reading_id)
        self.assertFalse(reading.simulada)
        self.assertEqual(reading.volumen_litros, Decimal('0.732'))

    def test_invalid_token_fails_without_partial_changes(self):
        self.environment['ESP32_TOKEN'] = 'invalido'
        with self.assertRaises(CommandError):
            self.prepare()
        self.assertFalse(DispositivoAgua.objects.exists())
        self.assertFalse(Estanque.objects.exists())

    def test_missing_token_preserves_local_device(self):
        self.environment['ESP32_TOKEN'] = ''
        tank = Estanque.objects.create(tipo='agua', nombre='Prototipo', capacidad_litros=1, umbral_pct=30)
        device = DispositivoAgua.objects.create(codigo='agua-esp32', estanque=tank,
                                               token_hash=hash_token('z' * 43), simulador=False)
        self.prepare()
        device.refresh_from_db()
        self.assertEqual(device.token_hash, hash_token('z' * 43))
