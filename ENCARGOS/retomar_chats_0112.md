# Encargo · Banco: bajar los 6 chats del celular (01-12 tarde, copiloto)
Zona ÚNICA: el celular y la carpeta `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos`. NO tocas el programa (`RONALD\_analisis\*.py`, `SAAS`) ni `LO_QUE_FALTA_APRENDER.md`.

1. El celular está conectado por USB: `adb -s LNSWTCOZV8CABUSG` (adb: `capturador\herramientas\scrcpy\adb.exe`).
2. En el Google Drive del celular están los 6 zips exportados de WhatsApp «con fotos»: JOSE_ALBERTO, MARCOS_MEZA, FERNANDA_MARIA, YANAILDE (~78 MB), LIDIANE (~126 MB, su subida falló una vez: comprobar que esté entera) y KARINA (~618 MB). Bájalos TODOS a esta PC (los 3 primeros solo están en la portátil). Cómo se hizo en la mañana: relevo `_AGENTES_CENTRAL\relevos\8ef04de4.md` (el script drive_sync_v2 quedó en la portátil; rehazlo aquí más simple si hace falta).
3. Mira la pantalla del celular cada 2 min como máximo; no toques nada que no sea necesario. Máx 3 reintentos por chat.
4. Cada zip: comprobar íntegro (zipfile testzip) ANTES de extraer; nunca borrar un zip sin eso; zips originales en `chats_con_fotos\_tmp`. Extraer a `chats_con_fotos\<CHAT>`.
5. Avisa en `ENCARGOS\CHATS_LISTOS.txt` una línea por chat apenas esté comprobado (otra ventana empieza a estudiarlo en cuanto aparece; no esperes a tener los 6).
6. Final: tabla de los 6 (tamaño, zip íntegro, fotos/PDF/Excel extraídos, fechas que cubre) en `ENCARGOS\RESULTADO_chats.md`.

## Rutas en ESTA PC (RONMARTY)
Los relevos de esta mañana se hicieron en la portátil y nombran otras rutas. Aquí:
- `C:\SynologyDrive\SynologyDrive\brasilbanco` -> `C:\Users\lmigu\SynologyDrive\10.TRABAJO_LOCAL\brasilbanco`
- `C:\Users\lmigu\SynologyDrive\_AGENTES_CENTRAL` -> `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL`
- `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos` NO existe en esta PC (los 3 chats bajados están en la portátil).
Estado general: `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\relevos\retomar_brasilbanco_0112.md`. Lista maestra: `LO_QUE_FALTA_APRENDER.md`.
Reglas de Ronald: es nuevo en el negocio (explicar simple); no preguntar cómo aprender, comprobar con archivos (x de y); respaldo antes de editar; si Dota 2 (dota2.exe) se abre, pausar lo pesado.
Al terminar: escribe tu RESULTADO en `ENCARGOS\RESULTADO_<zona>.md` (qué quedó COMPROBADO con cifras, qué falta y por qué) y una línea en `RETOMAR.md`.
