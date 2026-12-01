# brasilbanco – notas para Claude
Sistema de control y conciliacion de remesas Brasil-Bolivia (ver README.md).

## AL ABRIR AQUÍ o si Ronald dice «retomar lo del banco» (30-11-2026)
Lee PRIMERO `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\relevos\retomar_caixa_helio_3011.md` y sigue su «LO QUE SIGUE» (CAIXA de Helio). Lo de «YA HECHO» no se repite. Ronald no recuerda frases exactas: cualquier «retomar / lo del banco / lo de ayer» lleva aquí.


## capturador/ (grabar la actividad de la persona para automatizar)
- `capturador.py` (PC + Android por adb/scrcpy), `generar_informe.py` (timeline.md + resumen.json). `.exe` en `capturador/dist/`.
- Para llevar a otra PC: `CARPETA_PARA_LLEVAR/CAPTURADOR/` (exe + herramientas/scrcpy + CAPTURAR.bat + LEEME.txt). Recompilar: `python -m PyInstaller --noconfirm --onefile --name capturador --hidden-import generar_informe --collect-all sounddevice capturador.py` y copiar el exe.
- Sesion = carpeta `sesiones/<fecha>/` (events.jsonl, frames/, audio.wav, android_video.mp4, timeline.md). F9 pausa, F10 termina.
- Probado: PC completa; Android (video, capturas con textos, app en primer plano, toques). No probado: app de banco real (puede salir negra por FLAG_SECURE).
- Datos sensibles de clientes: `sesiones/` y zips estan en .gitignore; nunca subirlos.
- Android: app en primer plano se lee con `dumpsys window | grep mFocusedApp` (mCurrentFocus falla con la barra de notificaciones).

## delegar/ (agy / Gemini para ahorrar tokens)
Skill `/delegar-agy` (`.claude/skills/delegar-agy`). Candado: Gemini solo escribe en `delegar/_TRABAJO_AGY/`. Usarlo para leer/analizar sesiones grandes, no para scripts cortos.

## Siguiente paso
Recibir el .zip de la primera sesion de la pareja, analizarlo (skill `analizar-sesion` via agy) y proponer que automatizar primero. Respetar: no automatizar login a bancos; usar extension de Chrome y fotos de extractos.

## RONALD/ (planillas de la casa de cambio NC Vargas, desde 30-11)
- Ejemplos que le mandaron: `RONALD/*.xlsx` (hoja por cliente REALES/taxa/ENVIADOS, y CAIXA ENVIOU/ENVIAMOS). 807 Excel ya llenados, bajados del WhatsApp de la empresa (Xiaomi 2201116TG, adb en `capturador/herramientas/scrcpy/adb.exe`): `RONALD/_whatsapp_excel/` (en .gitignore, datos de clientes). Muestra en texto: `RONALD/_analisis/MUESTRA_PLANILLAS.txt`.
- Celular: SOLO leer y copiar archivos; nunca escribir ni enviar en WhatsApp, ni abrir chats sin necesidad (los marca como leídos). Su WhatsApp quedó en 30-10.
- **Criterio de Ronald (30-11): «cuidado revises todo de manera innecesaria, porque son de muchos días».** Aprender con una MUESTRA (pocos días de pocos clientes, una serie seguida para ver el arrastre de saldo); los conteos y comprobaciones masivas van por script (0 tokens), nunca leyendo día por día.
- **Meta de Ronald (30-11): «necesitas armar un SaaS para automatizar, pero para ello necesitamos información… debes aprender todo».** En los grupos se usan **emojis y stickers para cerrar días, marcar pagos, etc.**: son parte del proceso y hay que catalogarlos (qué emoji/sticker = qué estado, quién lo pone, cuándo). Fuente preferida: chats EXPORTADOS por Ronald (WhatsApp → Exportar chat, .txt con hora y autor) a `RONALD/_chats/` (en .gitignore); leer pantalla por adb solo para casos puntuales.
- **Criterio de Ronald (30-11): «aprende todo, registra todo en un archivo que pueda ser consultado después para no volver a aprender algo que ya se sepa o por si hay dudas verificar, y no volver a gastar en algo que ya se hizo».** El archivo es `RONALD/COMO_SE_LLENA.md` (lo aprendido, con COMPROBADO/SUPOSICIÓN y cómo verificarlo) + su sección final «Registro de lo ya hecho» (fecha · qué se hizo · resultado · script o archivo para verificar). ANTES de investigar algo de NC Vargas: leer ese archivo; si ya está, no se repite. DESPUÉS de cada hallazgo o prueba: anotarlo ahí en la misma sesión.
