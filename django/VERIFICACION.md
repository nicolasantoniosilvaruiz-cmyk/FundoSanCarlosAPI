# Plan de pruebas y verificación

## Objetivo y estrategia

Verificar que los usuarios accedan únicamente a las funciones de su rol, que las mediciones y los retiros se registren correctamente y que web y Android consulten los mismos datos. Se combinan pruebas automatizadas de lógica e integración mediante el cliente de Django, con pruebas manuales del sensor, la aplicación Android y la entrega de notificaciones. Se consideran casos válidos, entradas inválidas, accesos sin autorización y reintentos.

## Ejecución automatizada del 10 de diciembre de 2026

Se ejecutó la suite completa en la copia local de trabajo, incluidos cambios todavía pendientes de publicar en GitHub. Resultado real: **55 pruebas aprobadas en 21.452 segundos**, código de salida 0, sin incidencias en las comprobaciones del sistema. La base de pruebas es independiente y se elimina al terminar; no se modificó la base desplegada en Render.

La salida completa está en `evidencias/pruebas_django_2026-12-10.txt`, desde la raíz del repositorio. Incluye los nombres de las pruebas y sus resultados individuales. El aviso de que falta `staticfiles` corresponde al entorno local de pruebas; no representa una prueba fallida. Render ejecuta `collectstatic` al construir el servicio.

| Área | Qué se comprueba |
| --- | --- |
| Autenticación y permisos | Inicio y cierre de sesión, contraseñas incorrectas, cambio de contraseña, revocación de sesiones y restricciones por rol. |
| Agua | Conversión de porcentajes a volumen, límites de entrada, fechas, lecturas atrasadas y capacidad visual sin alterar las mediciones. |
| Alertas | Apertura al bajar del umbral, recuperación de nivel y prevención de duplicados. |
| API y sincronización | Autenticación del dispositivo y del teléfono, validación de solicitudes, UUID y coherencia entre web y API móvil. |
| Empleados y petróleo | Creación, edición, consulta y desactivación de empleados, retiros, recargas, validación de cantidades, historial y conteo por empleado. |
| Despliegue | Validación de perfiles HTTPS y bases de datos, preparación repetible de cuentas y registro del ESP32 mediante token. Estas pruebas de configuración no demuestran una migración real a PostgreSQL. |

Código en ocho archivos de `django/monitoreo`: `tests.py`, `test_agua.py`, `test_agua_demo.py`, `test_movil.py`, `test_hosted.py`, `test_gestion_final.py`, `test_demo_sqlite.py` y `test_render_esp32.py`.

## Cómo reproducir y obtener una captura

Abrir `EJECUTAR_PRUEBAS_DJANGO.bat` en la raíz del repositorio. La ventana queda abierta al terminar para capturar el resumen `Ran 55 tests ... OK`. Requiere el entorno virtual preparado. También puede ejecutarse este comando desde la carpeta `django`:

```powershell
.\.venv\Scripts\python.exe manage.py test -v 2 --noinput
```

## Evidencia manual e integración con el teléfono

| Comprobación | Evidencia y estado |
| --- | --- |
| Lecturas físicas ESP32 → Render → web | El usuario confirmó recepción de lecturas y calibración. Adjuntar captura propia de consola y panel, con fecha y porcentaje coincidentes. La API pública informó una lectura real al 100 % durante la comprobación del paso 3. |
| Compilación Android 1.2 | Compilación estándar `:app:assembleDebug` completada y firma del APK verificada. Ver `android/QA_PRESENTACION.md`. |
| Acceso Android a Render | La API pública respondió HTTP 200 en salud, inicio de sesión, panel y cierre de sesión. Esto no sustituye la prueba visual en un teléfono. |
| Android y web desde distintas redes | Pendiente de prueba en el teléfono actualizado, comparación de niveles y acceso mediante datos móviles. |
| Notificación con el teléfono bloqueado | Pendiente de configurar Firebase en Render y realizar la prueba física de cruce del umbral. Los envíos externos en la suite usan dobles de prueba y no acreditan recepción en el teléfono. |

Para cada comprobación manual registrar fecha, pasos, resultado esperado, resultado observado, aprobado/fallido y captura o video. Las comprobaciones pendientes deben conservar ese estado hasta ejecutarlas.
