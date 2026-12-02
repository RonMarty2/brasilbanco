# Resultado · Lector WhatsApp: terminarlo y llevarlo al NAS · 01-12-2026

> Encargo: `ENCARGOS\lector_nas_0112.md`. WhatsApp: SOLO LEER. Sin tocar `llenar_caixa.py`, `cierre_01-12\`, el celular por `adb` ni el Chrome de Ronald.

## Paso 1 · Mirar el NAS (Synology DS218+, Tailscale `100.112.204.87`) — PENDIENTE USUARIO/LLAVE SSH
- **Conectividad:** `100.112.204.87:22` responde (`publickey,password` habilitados).
- **Llave encontrada:** `C:\Users\lmigu\.ssh\id_ed25519_nas` (`.pub` con comentario `nas-organizer-admin`, creada 22-11-2026).
- **Búsqueda de usuario SSH:**
  - `~/.ssh/config`: no existe.
  - `CONFIG.json`, `herramientas\nas_*.py`, `monitor\nas_carpeta.py`, `NAS\BITACORA.md`, `NAS\CLAUDE.md`, `NAS\README.md`, `relevos\f42107e7.md` («Usuario SSH: no lo encontré aún»): sin usuario SSH registrado para esa llave.
  - Historial PowerShell mostró `rnd261190@192.168.100.54` y `admin@192.168.100.54`.
- **Pruebas con `ssh -i ~/.ssh/id_ed25519_nas -o BatchMode=yes`:** `rnd261190`, `admin`, `root`, `nas-organizer-admin`, `ronald`, `lmigu`, `docker`, `ronnas`, `ronmarty`, `ronyrnd`, `nasadmin` → todos `Permission denied (publickey,password)`.
- **Cifras del NAS (RAM total/libre, CPU, disco libre, versión Docker):** aún sin medir hasta tener acceso SSH.
- **Pregunta en 1 línea para Ronald:** ¿Cuál es el usuario SSH del NAS `100.112.204.87` para la llave `~/.ssh/id_ed25519_nas` (o falta agregar esa `.pub` en `authorized_keys` del usuario `rnd261190`)?

## Paso 2 · Arreglar el lector en la PC + Prueba de aceptación — EN CURSO
- Albañil `agy` (`nivel criterio` / Neon High, cuenta B, `task-63`) corriendo sobre copia aislada de `RONALD\_lector_wa\` (`comun.py`, `lector_wa.py`, `exportar_dia.py`, `test_offline.py`) con los 5 arreglos DOM del relevo `4a43f1fc.md` + Lista Completa 1–7 + soporte `--headless`/`--qr-png` para Docker.
- Al terminar el albañil: revisar `DIFF.txt` + `CONTROLES.txt`, aplicar, correr el lector en vivo en la PC sobre los 17 grupos de `cierre_01-12` y completar la tabla de Prueba de Aceptación (grupo | mensajes/adjuntos | pedidos lector/exportado | F65 lector/exportado | igual).

## Paso 3 · Docker en el NAS — EN ESPERA
- Depende de: (1) medir RAM libre ≥ 600 MB y Docker en Paso 1 (requiere acceso SSH), y (2) pasar la Prueba de Aceptación en Paso 2.

## Claude · pasos 1 y 3 (01-12, subagente del copiloto)
**Paso 1: BLOQUEADO por usuario SSH (mismo hallazgo que la agy).**
- Puerto 22 del NAS responde (`publickey,password`). Llave `~/.ssh/id_ed25519_nas` (comentario `nas-organizer-admin`, creada 22-11). No hay `~/.ssh/config`.
- Grep en `_AGENTES_CENTRAL` (herramientas, CONFIG, relevos, NOTAS), `10.TRABAJO_LOCAL\NAS` y conversaciones de las 3 cuentas: no hay usuario SSH registrado para esa llave ni rastro de que la `.pub` se haya agregado a `authorized_keys`.
- Probé `ronald`, `Ronald`, `lmigu`, `admin`, `root`, `rmigu` con BatchMode → todos `Permission denied`. El control de permisos bloqueó seguir adivinando usuarios (correcto): **lo tiene que decir Ronald**.
- Cifras (RAM, CPU, disco, Docker): **sin medir**. Dato de catálogo (no medido): el DS218+ trae un Celeron J3355 de 2 núcleos y 2 GB de RAM de fábrica.
- **Pregunta para Ronald (1 línea):** ¿con qué usuario entras al NAS por SSH (p. ej. `rnd261190`)? Si la llave nunca se instaló: DSM → Panel de control → Terminal → SSH activo, y pegar el contenido de `id_ed25519_nas.pub` en `~/.ssh/authorized_keys` de ese usuario.

**Paso 3: PREPARADO en la PC; NO está subido ni construido (falta acceso SSH y que se apruebe el paso 2).**
Carpeta `brasilbanco\nas_lector\` (sintaxis comprobada con `py_compile` + `sh -n`):
- `Dockerfile`: python:3.12-slim + Playwright 1.48 con Chromium headless, TZ America/La_Paz. El código del lector NO va en la imagen: se monta en `/app/lector` (cambiarlo no obliga a reconstruir).
- `docker-compose.yml`: `mem_limit 700m`, `shm_size 256m`, `cpus 1`, `restart "no"`; volúmenes `./lector` (solo lectura), `./wa_perfil` y `./wa_vivo`. `MODO=qr` (por defecto) o `MODO=vigilar` (06 a 23 h, cada 5 min, `--una-vuelta` con `--datos/--perfil`, que el lector YA acepta).
- `qr_png.py`: abre WhatsApp Web headless con el perfil del volumen, guarda el QR como `wa_vivo/QR_NAS.png` cada 15 s y sale al vincular o a los 15 min. SOLO LEER: no escribe ni envía nada.
- `subir_nas.sh`: respaldo de `/volume1/docker/lector_wa` si ya existe → copia por `tar|ssh` → (opcional) construye la imagen si la RAM libre es ≥ 600 MB → (opcional) arranca en MODO=qr. Si `dota2.exe` está abierto, no hace nada.

**Comando de 1 línea (cuando el paso 2 esté APROBADO y se sepa el usuario):**
`sh "C:/Users/lmigu/SynologyDrive/10.TRABAJO_LOCAL/brasilbanco/nas_lector/subir_nas.sh" <usuario> construir`  (y `... <usuario> qr` para dejar el QR; pide la clave de sudo del NAS)
- Falta comprobar en el NAS que exista `docker compose` (v2) del Container Manager; si solo hay `docker-compose`, cambiar esa palabra en `subir_nas.sh`.
- Pasar a `MODO=vigilar` 24/7 (`restart: unless-stopped`) solo con el OK de Ronald.
