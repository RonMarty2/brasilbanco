# Retomar brasilbanco (actualizado 01-12-2026 23:27 · listo para «sigue» el 02-12)

> **REGLA DE CONTINUIDAD (Ronald, 01-12 23:26):** Si Ronald dice «sigue», «retoma» o «lo del banco», **empieza DIRECTO por el punto 1 de «LO QUE SIGUE SIN PREGUNTAR»** usando este archivo. **NO repitas nada de «YA TERMINADO»** ni le vuelvas a pedir datos que ya están anotados abajo.

## YA TERMINADO (NO REPETIR)
- **Prueba de fuego Noche 1 (`01/12/2026`) — 100 % CERRADA (`ENCARGOS\RESULTADO_cierre_0112_terminar.md`, `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\COMPARACION.md`):**
  - **21 / 21 grupos con datos completos: IGUALES al centavo (`0,00 Bs`, 100 %)** a ciegas, recalculados con LibreOffice headless (`14/14` con Excel de Sibie —incluidos `KARINA 1.219,62`, `YANAILDE 459.198,3787` con 39/39 vouchers BB a `2,12`, `REI_DO_CAMBIO`, `ADRIANO`, `ORION`, `RICHARD`— + `7/7` sin movimiento).
  - **Prueba sin regresión:** **12 / 12 grupos previos en `0,00 Bs`** tras los cambios en `RONALD\_analisis\llenar_caixa.py` (`bak_0112c.py`).
  - **2 grupos `POR CONFIRMAR`** por `<Multimedia omitido>` al exportar: `JAPA` (`+591 67771753`, `10:42` y `10:49` ×2; falta Pix `14.000 R$`) y `STALIN` (`+55 65 9958-7055`, `16:39`; falta Pix `516,43 R$`). El motor avisa sin inventar montos.
  - **1 grupo `NO APLICA`:** `ARTHUR_DOLAR` (USD/USDT). **NADA se envió a ningún grupo.**
  - **Aprendizajes ya guardados** en `.claude\skills\caixa-diaria\SKILL.md` y `RONALD\COMO_SE_LLENA.md` (registro `01-12 (19)`).
- **Lector WhatsApp en el NAS — Paso 3 (Docker) ya preparado en PC:** `brasilbanco\nas_lector\` (`Dockerfile`, `docker-compose.yml`, `qr_png.py`, `subir_nas.sh`, sintaxis OK). Ver `ENCARGOS\RESULTADO_lector_nas_0112.md`.
- **Plan de 5 noches (decisión A de `SAAS\PLAN.md`):** Noche 1 (`01/12`) superada (`21/21 = 100 %` sobre datos completos). Faltan Noches 2 a 5 (`02/12` al `05/12`).

## LO QUE SIGUE SIN PREGUNTAR (al decir «sigue» mañana `02/12`)
1. **Revisar y cerrar Paso 2 del lector de WhatsApp (`RONALD\_lector_wa\`):** comprobar si terminó la entrega agy de la ventana `c521116c` (`20261201-225411_codigo`, arreglos DOM + `--headless`/`--qr-png`), revisar `DIFF.txt`/`CONTROLES.txt`, aplicar si pasa, y correr la prueba de aceptación en vivo comparando el lector contra el chat exportado del `01/12` (anotar en `ENCARGOS\RESULTADO_lector_nas_0112.md`).
2. **Resumen corto de avances previos de la noche `01/12`** (punto 4 de `ENCARGOS\retomar_cajas_lector_0212_agy.md`): leer en 5 líneas `ENCARGOS\RESULTADO_claude_apps_0112.md` y `ENCARGOS\RESULTADO_lector_nas_0112.md` y reportar estado real sin rehacer trabajo.
3. **Noche 2 de la prueba de fuego (`02/12`, al cierre ~20:30):** repetir el cierre a ciegas sobre los chats del `02/12` (sin enviar nada a ningún grupo) para sumar 2 de 5 noches iguales hacia el SaaS.
4. *(Opcional, solo si el celular Xiaomi está conectado por USB con adb):* intentar rescatar de `/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Images` (fecha `20261201`) las 2 fotos Pix omitidas de `JAPA` (`14.000 R$`) y `STALIN` (`516,43 R$`) para llevar el cierre `01/12` de `21/21` a `23/23` (ver paso 2 de `ENCARGOS\retomar_cajas_lector_0212_agy.md`).

## LO ÚNICO QUE DEPENDE DE RONALD (no se puede adivinar solo)
1. **Acceso SSH al NAS (`100.112.204.87`):** para subir el lector Docker al NAS (Paso 1 y 3 de `ENCARGOS\RESULTADO_lector_nas_0112.md`), hace falta que Ronald confirme el usuario SSH (ej. `rnd261190`) o habilite la llave `~/.ssh/id_ed25519_nas.pub` en `~/.ssh/authorized_keys` del NAS. **Sin eso, los pasos 1–3 de arriba igual avanzan solos en la PC.**
2. **Si quiere rescatar las 2 fotos faltantes de `JAPA`/`STALIN` del `01/12`:** el celular de la empresa debe estar conectado por cable (si no está, igual seguimos con `02/12`).

## NO TOCAR / CANDADOS
- **NADA se envía a ningún grupo de WhatsApp.** WhatsApp = **SOLO LEER**.
- No tocar el Chrome personal de Ronald ni borrar zips sin verificar `zipfile.ZipFile.testzip() is None`.
- Recalcular siempre totales de Excel con **LibreOffice headless** (`C:\Program Files\LibreOffice\program\soffice.exe`), nunca confiar en `openpyxl data_only=True` sin recalcular.
- Motor agy en `brasilbanco`: `$env:AGY_PROYECTO='C:\Users\lmigu\SynologyDrive\10.TRABAJO_LOCAL\brasilbanco\delegar'` con `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\motor_agy\agy_run.py`.
