import json
import os
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from .models import DispositivoAgua, Estanque, Medicion, MovimientoPetroleo, Usuario


class PersistentBootstrapTests(TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'usuarios.json'
        self.path.write_text(json.dumps({'empleados': [
            {'username': 'admin', 'first_name': 'Encargado', 'last_name': 'Campo',
             'email': 'admin@example.org', 'rut': None, 'rol': 'administrador', 'is_active': True},
            {'username': 'trabajador', 'first_name': 'Empleado', 'last_name': 'Fundo',
             'email': 'trabajador@example.org', 'rut': '12345678-5', 'rol': 'trabajador', 'is_active': True},
        ]}), encoding='utf-8')
        self.environment = {'USUARIOS_RESPALDO': str(self.path),
                            'DEMO_ADMIN_PASSWORD': 'demo' + 'administrador',
                            'DEMO_TRABAJADOR_PASSWORD': 'demo' + 'trabajador', 'ESP32_TOKEN': 'x' * 43}

    def prepare(self):
        with patch.dict(os.environ, self.environment):
            call_command('preparar_postgres', stdout=StringIO())

    def test_import_and_restart_preserve_changes(self):
        self.prepare()
        worker = Usuario.objects.get(username='trabajador')
        self.assertEqual(worker.first_name, 'Empleado')
        self.assertEqual(worker.rut, '12345678-5')
        self.assertTrue(worker.check_password(self.environment['DEMO_TRABAJADOR_PASSWORD']))
        worker.set_password('Clave-modificada_982!')
        worker.first_name = 'Nuevo nombre'
        worker.is_active = False
        worker.save()
        water = Estanque.objects.get(tipo='agua')
        self.assertEqual(water.capacidad_litros, 1)
        water.umbral_pct = 35
        water.save()
        counts = (Medicion.objects.count(), MovimientoPetroleo.objects.count())
        self.path.unlink()
        self.prepare()
        worker.refresh_from_db()
        water.refresh_from_db()
        self.assertTrue(worker.check_password('Clave-modificada_982!'))
        self.assertEqual(worker.first_name, 'Nuevo nombre')
        self.assertFalse(worker.is_active)
        self.assertEqual(water.umbral_pct, 35)
        self.assertEqual(counts, (Medicion.objects.count(), MovimientoPetroleo.objects.count()))
        self.assertEqual(DispositivoAgua.objects.count(), 1)

    def test_invalid_device_token_rolls_back_import(self):
        self.environment['ESP32_TOKEN'] = 'incorrecto'
        with self.assertRaises(CommandError):
            self.prepare()
        self.assertFalse(Usuario.objects.exists())

    def test_missing_backup_does_not_create_default_accounts(self):
        self.path.unlink()
        with self.assertRaises(CommandError):
            self.prepare()
        self.assertFalse(Usuario.objects.exists())
