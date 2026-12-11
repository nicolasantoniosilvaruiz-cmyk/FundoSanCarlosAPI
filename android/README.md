# Fundo San Carlos para Android

App nativa Java para Android 8.0 o posterior. Comparte cuentas y registros con la web mediante la API de Django. La base central desplegada es PostgreSQL; el teléfono utiliza una SQLite propia para consultar el último panel guardado sin conexión. Las escrituras requieren conexión con el servidor.

## Versión 1.2 conectada a Render

El servidor predeterminado es **https://fundosancarlosapi.onrender.com**. Abre la carpeta `android` en Android Studio, utiliza el JDK integrado y prepara Android SDK 36.1 y Build-Tools 36.0.0. Selecciona el teléfono y usa **Run ▶** para compilar e instalar. El teléfono no necesita la IP del PC ni un túnel USB para acceder a Render.

Una sesión que apuntaba a otro servidor se limpia al actualizar; inicia sesión con una cuenta del servidor elegido. Las lecturas del ESP32 llegan por el receptor del PC y se consultan en web y Android. El panel consulta cada 2 segundos mientras está visible, más el tiempo de red.

La propiedad `SAN_CARLOS_SERVER_URL` de Gradle o `local.properties` permite cambiar explícitamente el destino HTTPS al compilar. Los archivos particulares del SDK y Firebase están excluidos de Git. Los APK no se incluyen en el repositorio: compila la versión actual desde el código fuente.

## Revisar la copia local del profesor

El procedimiento completo está en [LEEME_PROFESOR.txt](../LEEME_PROFESOR.txt).

1. En `android/local.properties`, conserva `sdk.dir` y agrega `SAN_CARLOS_SERVER_URL=` con el valor vacío. Elimina cualquier propiedad global de Gradle que la anule.
2. Sincroniza Gradle y compila una versión **debug** con Run. El valor vacío habilita **Opciones de conexión** en la pantalla de ingreso.
3. Ejecuta `INICIAR_WEB.bat` desde la raíz del repositorio. Conecta el PC y el teléfono al mismo Wi-Fi.
4. En Opciones de conexión escribe `http://IP-DEL-PC:8000`, usando la IPv4 que imprime el lanzador. Inicia sesión con las credenciales de la copia local.
5. Si el servidor guardado anteriormente no está disponible, usa **Cuenta → Volver a configurar conexión**, disponible en esta compilación debug sin URL integrada.

Si el Wi-Fi impide comunicar equipos, cierra el Django anterior y ejecuta desde la raíz:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar_revision.ps1 -Usb
```

Mantén un solo teléfono por USB con depuración autorizada y Platform-Tools instalado. En Android utiliza `http://127.0.0.1:8000`. Esta alternativa utiliza el auxiliar de revisión conservado; no requiere un iniciador USB separado.

Para volver al servidor público, elimina la línea vacía `SAN_CARLOS_SERVER_URL=` o establece la URL de Render y recompila.

## Notificaciones con pantalla bloqueada

El panel funciona sin Firebase. Para recibir avisos en una compilación nueva:

1. Registra en Firebase la app con identificador `cl.fundosancarlos.app`. Descarga su `google-services.json` y colócalo en `android/app/google-services.json`. Recompila e instala. La configuración se lee durante la construcción.
2. Configura Django con una cuenta de servicio del mismo proyecto autorizada para Firebase Cloud Messaging. Su archivo JSON privado es distinto del archivo Android.
3. En Render, guarda ese JSON como archivo secreto, por ejemplo `firebase-admin.json`, y configura `FIREBASE_PROJECT_ID` y `GOOGLE_APPLICATION_CREDENTIALS=/etc/secrets/firebase-admin.json`. Para un Django local, configura las mismas variables con la ruta privada del PC antes de iniciar `INICIAR_WEB.bat`.
4. Entra como administrador en Android y abre **Alertas**. Permite las notificaciones y comprueba **Avisos activados en este teléfono**. Si Android ya las bloqueó, el botón abre los ajustes de notificaciones de San Carlos.
5. Con umbral al 30 %, comienza por encima del umbral, bloquea el teléfono y baja del 30 %. Una nueva lectura inferior no repite la alerta activa; recuperar el nivel permite una alerta futura.

Se necesita internet en el servidor y en el teléfono, con servicios de Google Play disponibles. El permiso de San Carlos es independiente del permiso de Chrome. La aceptación de un mensaje por FCM no sustituye la comprobación de su recepción en el teléfono.

Guías oficiales: [configurar Firebase en Android](https://firebase.google.com/docs/android/setup) y [autorizar FCM HTTP v1](https://firebase.google.com/docs/cloud-messaging/auth-server).

## Alcance y verificación

La app incluye roles, monitoreo, umbral e historial de alertas, retiros de petróleo, gestión de empleados e historial individual según permisos. La identificación RFID y el control de una válvula física quedan fuera de esta demostración. Consulta [QA_PRESENTACION.md](QA_PRESENTACION.md) y el [plan de pruebas](../django/VERIFICACION.md).
