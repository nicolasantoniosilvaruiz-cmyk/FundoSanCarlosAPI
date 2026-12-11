# Lecturas reales de agua con el ESP32

El ESP32 entrega el porcentaje por USB al PC. El receptor conservado en `recibir_esp32.ps1` envía los datos a Django en Render; web y Android consultan esa misma API. No hay cambios de cableado, sketch ni filtro por esta limpieza del repositorio.

## Inicio para la demostración

1. Comprueba el servicio web y PostgreSQL en Render. Abre **https://fundosancarlosapi.onrender.com** para despertar el servicio si estaba suspendido.
2. Conecta el ESP32 al PC por un cable USB de datos. Cierra el Monitor Serie, el Serial Plotter y cualquier receptor anterior que use el mismo COM.
3. Desde la raíz del repositorio, abre **INICIAR_LECTURAS_RENDER.bat**. Comprueba que indique `https://fundosancarlosapi.onrender.com` como servidor. Detecta el puerto o solicita elegirlo si hay varios.
4. Si hace falta calibrar, deja el recipiente vacío y pulsa **V**. Espera la confirmación; llena con **1 litro** y pulsa **L**. Mantén firme el sensor, con distancia suficiente respecto del agua en el nivel máximo.
5. Espera **Guardada en Django**. Retira agua con la manguera y compara el porcentaje en la web pública y Android. Pulsa **Q** para salir del receptor.

El PC debe permanecer encendido, con internet, el ESP32 por USB y la ventana del receptor abierta. El teléfono necesita internet; puede utilizar otra red. No hace falta iniciar Django localmente, abrir Android Studio ni ejecutar Cloudflare.

## Token y código conservados

El receptor lee el archivo privado `.esp32-render-token` de la raíz. Su valor debe coincidir con `ESP32_TOKEN` en Render. **GENERAR_TOKEN_RENDER.bat** crea ese archivo si falta o copia el existente al portapapeles. Si se renueva, también se debe actualizar Render; no renueves un token operativo antes de presentar.

El sketch es `NivelAgua.ino` y necesita `FiltroNivel.h` en la misma carpeta de Arduino. Si ya está cargado y funciona, no es necesario volver a subirlo. Mantiene el formato `Distancia: … cm | Nivel: … %` a 115200 baudios y el filtro de estabilización.

El receptor intenta enviar cada 2 segundos, más el tiempo de la petición. Android consulta el panel cada 2 segundos y la web cada 3 segundos. La capacidad representada puede configurarse desde Registro de lecturas; el porcentaje se convierte a volumen según la configuración del servidor. Para representar el recipiente de 1 litro, selecciona 1 L y se muestran mL.

## Aviso de nivel bajo

Con umbral al 30 %, comienza por encima del umbral y confirma el nivel en el teléfono. Comprueba que los avisos estén activados, bloquea el teléfono y retira agua hasta quedar por debajo del 30 %. El servidor usa Firebase para notificar al administrador. Para repetir, recupera primero el nivel. Las instrucciones de Firebase están en [la guía Android](../android/README.md).

## Diagnóstico

| Síntoma | Qué revisar |
| --- | --- |
| No aparece el COM | Cable USB de datos y puerto que aparece al conectar el ESP32. |
| Acceso denegado al COM | Cerrar Monitor Serie, Serial Plotter y otros receptores. |
| Pendiente de calibrar | V con el recipiente vacío y L con el litro de referencia, esperando cada confirmación. |
| Sin lectura válida | Posición del sensor, espacio libre, conexiones y montaje original. |
| Render no confirma la lectura | Internet del PC, acceso a la web pública y disponibilidad del servicio. El receptor reintenta la lectura pendiente con el mismo UUID. |
| HTTP 401 | Token local coincidente con `ESP32_TOKEN` y dispositivo `agua-esp32` registrado en el servidor. |
| Porcentaje distinto en el panel | Esperar confirmación, actualizar y comprobar que se consulta la URL pública. |

Tras una interrupción breve se reintenta la lectura pendiente; no se almacenan todas las mediciones generadas durante el corte. Para revisar la web sin el prototipo, usa [LEEME_PROFESOR.txt](../LEEME_PROFESOR.txt).
