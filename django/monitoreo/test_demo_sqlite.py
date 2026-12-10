import os
import runpy
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from .models import Estanque, Usuario


class DemoSQLiteTests(TestCase):
    def test_demo_accepts_passwords_related_to_account_names(self):
        config = {'DEMO_ADMIN_PASSWORD': 'demo' + 'administrador',
                  'DEMO_TRABAJADOR_PASSWORD': 'demo' + 'trabajador'}
        with patch.dict(os.environ, config):
            call_command('preparar_demo_publica', actualizar_claves=True, stdout=StringIO())
        for username, key in [('admin', 'DEMO_ADMIN_PASSWORD'),
                              ('trabajador', 'DEMO_TRABAJADOR_PASSWORD')]:
            self.assertTrue(Usuario.objects.get(username=username).check_password(config[key]))

    def test_replaces_fixture_passwords_without_resetting_data(self):
        user = Usuario.objects.create_user(username='admin', password='FundoDemo2026!', rol='administrador')
        config = {'DEMO_ADMIN_PASSWORD': 'Montes-del-sur_971!', 'DEMO_TRABAJADOR_PASSWORD': 'Cosecha-lago_842!'}
        with patch.dict(os.environ, config):
            call_command('preparar_demo_publica', actualizar_claves=True, stdout=StringIO())
            user.refresh_from_db()
            hashed = user.password
            call_command('preparar_demo_publica', actualizar_claves=True, stdout=StringIO())
        user.refresh_from_db()
        self.assertTrue(user.check_password(config['DEMO_ADMIN_PASSWORD']))
        self.assertEqual(hashed, user.password)
        self.assertEqual(Estanque.objects.count(), 2)

    def test_sqlite_and_both_https_origins(self):
        with patch.dict(os.environ, {
            'DJANGO_SECRET_KEY': 'z' * 50,
            'RENDER_EXTERNAL_URL': 'https://fundo.onrender.com',
            'DJANGO_PUBLIC_ORIGIN': 'https://fundo.netlify.app',
        }):
            config = runpy.run_module('config.demo_sqlite')
        self.assertEqual(config['DATABASES']['default']['ENGINE'], 'django.db.backends.sqlite3')
        self.assertEqual(config['ALLOWED_HOSTS'], ['fundo.onrender.com', 'fundo.netlify.app'])
        self.assertEqual(len(config['CSRF_TRUSTED_ORIGINS']), 2)
        self.assertFalse(config['DEBUG'])
        self.assertTrue(config['SESSION_COOKIE_SECURE'])
