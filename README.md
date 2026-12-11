# Fundo San Carlos

Monitoreo de agua con ESP32, control de petróleo y gestión de empleados. El repositorio mantiene separados los proyectos `django`, `android` y `arduino`.

## Demostración desplegada

- Web y API: **https://fundosancarlosapi.onrender.com**.
- Django utiliza PostgreSQL en Render; Android consulta la misma API mediante HTTPS.
- El PC recibe el porcentaje del ESP32 por USB y lo envía a Render con `INICIAR_LECTURAS_RENDER.bat`.
- Las notificaciones Android utilizan Firebase Cloud Messaging. No se necesita Cloudflare, una IP de red local ni Django ejecutándose en el PC.

Para presentar: comprobar el servicio web y PostgreSQL, conectar el ESP32, cerrar el Monitor Serie, ejecutar el receptor y comprobar el porcentaje en web y Android. Si hace falta, calibrar con V en vacío y L con el volumen máximo de referencia. Mantener el PC y el teléfono con internet.

## Archivos de entrada

| Archivo o carpeta | Uso |
| --- | --- |
| `INICIAR_LECTURAS_RENDER.bat` | Recibir lecturas del ESP32 y enviarlas al servidor público. |
| `GENERAR_TOKEN_RENDER.bat` | Preparar o volver a copiar el token privado del receptor. Una renovación exige actualizar también `ESP32_TOKEN` en Render. |
| `INICIAR_WEB.bat` | Preparar y ejecutar una copia local independiente con SQLite, para revisión del profesor. |
| `EJECUTAR_PRUEBAS_DJANGO.bat` | Ejecutar las pruebas automatizadas en una base de pruebas independiente. |
| `LEEME_PROFESOR.txt` | Instrucciones y credenciales de la copia local, incluido Android por Wi-Fi o USB. |
| `arduino/GUIA_LECTURA_REAL.md` | Inicio, calibración y diagnóstico del prototipo. |
| `android/README.md` | Compilación, conexión y notificaciones de Android. |
| `django/README.md` | Backend, revisión local y configuración del alojamiento. |
| `django/VERIFICACION.md` y `evidencias/` | Plan de pruebas y resultados registrados. |
| `MIGRAR_POSTGRES.txt` | Procedimiento utilizado para pasar del alojamiento temporal a PostgreSQL. |

La copia SQLite incluida sirve para revisión local; sus registros son independientes de PostgreSQL. Los datos de demostración cargados en Render no se transfieren automáticamente a esa copia.

Las credenciales de Firebase, tokens, configuraciones particulares del SDK y respaldos privados están excluidos de Git. Android puede consultar el panel sin configuración de Firebase; para recibir notificaciones en una compilación nueva se necesita el `google-services.json` del proyecto correspondiente.
