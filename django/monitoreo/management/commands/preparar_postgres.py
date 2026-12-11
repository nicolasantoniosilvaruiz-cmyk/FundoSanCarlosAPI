"""Inicializa la presentación persistente sin restablecer cuentas al reiniciar."""
import json
import os
from decimal import Decimal
from pathlib import Path

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from monitoreo.models import Estanque, Medicion, MovimientoPetroleo, Usuario


class Command(BaseCommand):
    help = 'Recupera las cuentas respaldadas en una base vacía y prepara estanques y ESP32.'

    @transaction.atomic
    def handle(self, *args, **options):
        if not Usuario.objects.exists():
            path = os.environ.get('USUARIOS_RESPALDO', '')
            if not path:
                raise CommandError('Configura USUARIOS_RESPALDO con el archivo privado de usuarios exportados.')
            try:
                data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
                accounts = data['empleados']
            except (OSError, ValueError, KeyError, TypeError) as exc:
                raise CommandError('No se pudo leer el respaldo privado de usuarios.') from exc
            passwords = {'admin': 'DEMO_ADMIN_PASSWORD', 'trabajador': 'DEMO_TRABAJADOR_PASSWORD'}
            if (not isinstance(accounts, list) or len(accounts) != 2
                    or any(not isinstance(item, dict) for item in accounts)
                    or {item.get('username') for item in accounts} != set(passwords)):
                raise CommandError('Este respaldo debe contener las dos cuentas verificadas: admin y trabajador.')
            for item in accounts:
                name = item['username']
                password = os.environ.get(passwords[name], '')
                if len(password) < 12:
                    raise CommandError(f'Configura {passwords[name]} con al menos 12 caracteres.')
                user = Usuario(username=name, first_name=item.get('first_name', ''),
                               last_name=item.get('last_name', ''), email=item.get('email', ''),
                               rut=item.get('rut') or None, rol=item.get('rol'),
                               is_active=item.get('is_active', True))
                try:
                    validate_password(password)
                    user.full_clean(exclude=['password'])
                except ValidationError as exc:
                    raise CommandError('Revisa los campos y las claves de las cuentas respaldadas.') from exc
                user.set_password(password)
                user.save()
            self.stdout.write('Datos de las dos cuentas recuperados; contraseñas tomadas del entorno.')
        else:
            self.stdout.write('Cuentas existentes conservadas, sin restablecer contraseñas ni perfiles.')

        water, new = Estanque.objects.get_or_create(tipo='agua', defaults={
            'nombre': 'Estanque de agua', 'capacidad_litros': Decimal('1'), 'umbral_pct': 30,
        })
        if new:
            Medicion.objects.create(estanque=water, volumen_litros=Decimal('0.780'), simulada=True)
        # Conserva usuarios, capacidades, umbrales y registros en arranques posteriores.
        call_command('preparar_demo_publica', stdout=self.stdout)
        if not MovimientoPetroleo.objects.exists():
            call_command('preparar_petroleo', stdout=self.stdout)
        self.stdout.write('Preparación persistente terminada.')
