# Backend Django de Fundo San Carlos

Sirve las pantallas web y la API que utiliza Android. Registra porcentajes de agua, alertas, empleados, retiros y recargas de petróleo. Las cuentas tienen roles administrador y trabajador; el servidor controla los permisos.

## Servicio desplegado

Web y API: **https://fundosancarlosapi.onrender.com**. El despliegue utiliza PostgreSQL, el perfil `config.hosted` y Gunicorn. Android y el receptor del PC mantienen esa misma URL. Firebase Cloud Messaging envía avisos de nivel bajo a las sesiones Android de administradores vinculados.

El ESP32 entrega el porcentaje por USB; `INICIAR_LECTURAS_RENDER.bat`, en la raíz del repositorio, lo envía a `/api/agua/mediciones/`. Consulta la [guía del prototipo](../arduino/GUIA_LECTURA_REAL.md). No hace falta iniciar Django en el PC para utilizar Render.

## Revisión local para el profesor

Desde la raíz del repositorio, ejecuta `INICIAR_WEB.bat`. Prepara `django/.venv`, instala los requisitos, aplica las migraciones y arranca en el puerto 8000. Abre **http://127.0.0.1:8000/**. Los datos de `django/db.sqlite3` son una copia independiente de la base pública.

| Rol | Usuario | Contraseña inicial de la copia local |
| --- | --- | --- |
| Administrador | admin | FundoDemo2026! |
| Trabajador | trabajador | CampoDemo2026! |

Las instrucciones para Android local, Wi-Fi y el respaldo por USB están en [LEEME_PROFESOR.txt](../LEEME_PROFESOR.txt). Android 1.2 utiliza Render por defecto: para compilar una versión local de depuración, debe quedar `SAN_CARLOS_SERVER_URL=` vacío en su `local.properties`.

Para preparar el entorno sin dejar Django ejecutándose, desde la raíz:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar_revision.ps1 -Preparar
```

Después, desde esta carpeta, puedes iniciar Django directamente:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

El lanzador `INICIAR_WEB.bat` selecciona explícitamente SQLite y el perfil de desarrollo, evitando modificar PostgreSQL. Si inicias manualmente desde una terminal con variables del alojamiento, usa `DJANGO_SETTINGS_MODULE=config.settings` y `DB_ENGINE=sqlite`.

## Funciones de la revisión

- Iniciar sesión con ambos roles; comprobar restricciones y cambio de contraseña.
- Crear, consultar, editar y desactivar empleados, con RUT, correo e historial individual de retiros.
- Registrar retiros y recargas de petróleo con validación de cantidades y control de reintentos.
- Registrar porcentajes de agua manualmente cuando no está el prototipo.
- Configurar el umbral y comprobar apertura, resolución y prevención de alertas duplicadas.
- Ajustar la capacidad visual sin cambiar el porcentaje ni la lógica de medición.

La web consulta los niveles cada 3 segundos y Android cada 2 segundos mientras el panel está visible, más el tiempo de red. Las lecturas se consideran desactualizadas después de cinco minutos. Se abre una alerta cuando el porcentaje es **menor** al umbral; igualarlo o superarlo resuelve la alerta. El petróleo no genera alertas de agua.

## Configuración del alojamiento existente

`render.yaml` documenta el servicio web. Las variables y archivos privados se configuran en Render:

- `DJANGO_SETTINGS_MODULE=config.hosted` y `DATABASE_URL` de PostgreSQL.
- `DJANGO_SECRET_KEY`, conservada entre despliegues.
- `ESP32_TOKEN`, coincidente con el token del receptor.
- `FIREBASE_PROJECT_ID` y `GOOGLE_APPLICATION_CREDENTIALS`, con el archivo secreto de la cuenta de servicio.
- `USUARIOS_RESPALDO`, para la importación inicial de las dos cuentas en una base vacía, y sus claves iniciales en las variables `DEMO_*_PASSWORD`.

Construcción y arranque actuales:

```bash
pip install -r requirements-hosted.txt && python manage.py collectstatic --noinput
python manage.py migrate --noinput && python manage.py preparar_postgres && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60
```

`preparar_postgres` conserva las cuentas y registros existentes en reinicios posteriores. No hay que volver a migrar desde SQLite para cada demostración. El procedimiento de transición está en [MIGRAR_POSTGRES.txt](../MIGRAR_POSTGRES.txt).

## Pruebas y estructura

Ejecuta `EJECUTAR_PRUEBAS_DJANGO.bat` desde la raíz, o desde esta carpeta:

```powershell
.\.venv\Scripts\python.exe manage.py test -v 2 --noinput
```

Las pruebas usan una base independiente. El plan y las ejecuciones registradas están en [VERIFICACION.md](VERIFICACION.md).

`config/` contiene perfiles y rutas; `monitoreo/` modelos, servicios, formularios, vistas y pruebas; `migrations/` conserva la historia completa del esquema; `templates/` y `static/` contienen la interfaz. Se mantienen los auxiliares de desarrollo y pruebas que aún tienen dependencias, aunque no se utilicen durante la presentación.

La identificación RFID y el control de una válvula física quedan fuera de esta demostración. La recuperación de la conexión del receptor no equivale a almacenar todas las mediciones durante una interrupción.
