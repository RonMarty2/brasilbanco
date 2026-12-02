# Resultado · LECTOR DE WHATSAPP EN LA PC (empresa, SOLO LEER) · 01-12-2026

> Encargo: `ENCARGOS\lector_whatsapp_pc_0112.md` (incluido el **AGREGADO 01-12 ~22:00**).
> Zona de código: `C:\Users\lmigu\SynologyDrive\10.TRABAJO_LOCAL\brasilbanco\RONALD\_lector_wa\`
> Datos locales (fuera de SynologyDrive): `C:\Users\lmigu\brasil_fotos_local\wa_vivo\`
> Perfil propio de Playwright: `C:\Users\lmigu\brasil_fotos_local\wa_perfil\`
> **NO tocados:** `llenar_caixa.py`, `cierre_01-12\`, celular por `adb`, Chrome de Ronald, WhatsApp personal de Ronald. Nada enviado a nadie.

---

## 1. Qué hace (archivos creados en `RONALD\_lector_wa\`)

- **`lector_wa.py` (Python + Playwright, SOLO LEER):**
  - Abre **WhatsApp Web oficial** (`https://web.whatsapp.com`) en su **propia ventana de Chromium** con perfil persistente en `C:\Users\lmigu\brasil_fotos_local\wa_perfil\` (nunca toca el Chrome de Ronald).
  - La primera vez detecta el código QR, avisa en consola y en `wa_vivo\lector.log`, y espera limpio sin error hasta que Ronald lo escanee con el celular de la empresa (o hasta `Ctrl+C` / `--esperar-qr N`).
  - **Solo lectura estricta y ritmo humano:** nunca escribe en cajas de texto, nunca interactúa con `<footer>`, nunca hace clic en enviar/responder/reaccionar/borrar ni marca nada a propósito; hace pausas humanas aleatorias (`2,5–5,0 s`) entre grupos.
  - **Incremental:** guarda en `wa_vivo\<GRUPO>\mensajes.jsonl` (`id`, `fecha`, `hora`, `autor`, `texto`, `tipo`, `media`, `operadora_archivo`, `media_orig`, `es_saldo_operadora`, `ts_captura`) únicamente mensajes nuevos desde el último `id` registrado en `wa_vivo\estado.json` (escritura atómica). Preserva emojis (`❌`, `⚠️`, `🚀`) leyendo `<img alt="...">`.
  - **Comprobantes:** descarga imágenes y PDFs a `wa_vivo\<GRUPO>\<dd-mm>\media\<hora>_<id>.<ext>`.
  - **Cajas de operadoras (AGREGADO 01-12 ~22:00):** guarda aparte los `.xlsx` de cierre (`<GRUPO> dd.mm.aaaa.xlsx` / `ddmmyy.xlsx`) y los mensajes de saldo (`saldos_operadora.jsonl`) en `wa_vivo\<GRUPO>\<dd-mm>\operadora\`, separados de `media\`, únicamente como referencia para comparar contra nuestra caja armada a ciegas.
  - **Modos:** `--una-vuelta` (recorre grupos con movimiento nuevo y termina) y `--vigilar N` (repite cada `N` minutos; `Ctrl+C` cierra limpio). Log en `C:\Users\lmigu\brasil_fotos_local\wa_vivo\lector.log`.
- **`exportar_dia.py <dd-mm> <GRUPO>`:**
  - Lee `wa_vivo\<GRUPO>\mensajes.jsonl` + `<dd-mm>\media\` y arma el `.txt` en el **formato exacto** del «Exportar chat» del celular (`d/m/aaaa, HH:MM - Autor: ...`) más su `.zip` listo para `RONALD\_analisis\llenar_caixa.py` sin ningún cambio.
  - Recorta **solo la ventana del día** (desde el «encerrando» del día anterior inclusive —para arrastrar `SD ONTEM`— hasta el cierre de hoy).
  - **Nunca incluye** los `.xlsx` de cierre de las operadoras en el `.txt` ni en el `.zip`.
- **`comun.py`:** utilidades compartidas (normalización de nombres de grupo, fechas/horas ES/EN/PT, `estado.json` atómico, deduplicación `mensajes.jsonl`, detección de Excel y saldos de operadora).
- **`test_offline.py`:** suite de pruebas unitarias + integración completa sin red sobre `LIDIANE 01-12`.

---

## 2. Cómo se corre (1 línea)

- **Primera vez (escanear QR) y lectura de una pasada:**
  ```powershell
  python RONALD\_lector_wa\lector_wa.py --una-vuelta
  ```
- **Vigilar durante el día (cada 5 minutos, Ctrl+C corta limpio):**
  ```powershell
  python RONALD\_lector_wa\lector_wa.py --vigilar 5
  ```
- **Exportar un día listo para `llenar_caixa.py`:**
  ```powershell
  python RONALD\_lector_wa\exportar_dia.py 01-12 LIDIANE
  ```

---

## 3. Pruebas ejecutadas y evidencia

### A. Prueba sin QR escaneado (`lector_wa.py`)
Comando ejecutado (después de aplicar también el AGREGADO):
```powershell
python RONALD\_lector_wa\lector_wa.py --una-vuelta --esperar-qr 10
```
Resultado: **`exit code 0`**. Evidencia en `C:\Users\lmigu\brasil_fotos_local\wa_vivo\lector.log`:
```text
2026-12-01 22:07:58 | INFO | Iniciando lector_wa.py (SOLO LEER) | modo=una-vuelta | datos=C:\Users\lmigu\brasil_fotos_local\wa_vivo | perfil=C:\Users\lmigu\brasil_fotos_local\wa_perfil
2026-12-01 22:08:01 | INFO | Abriendo WhatsApp Web oficial (https://web.whatsapp.com) en ventana propia...
2026-12-01 22:08:02 | INFO | Cargando WhatsApp Web...
2026-12-01 22:08:03 | INFO | QR visible en la ventana de WhatsApp Web. Escanea con el celular de la empresa (Dispositivos vinculados -> Vincular un dispositivo). Esperando sin error (Ctrl+C para salir limpio)...
2026-12-01 22:08:13 | INFO | Tiempo --esperar-qr (10s) cumplido en estado 'qr'. Salida limpia sin error.
2026-12-01 22:08:13 | INFO | Finalizando limpio sin vinculación activa.
2026-12-01 22:08:14 | INFO | Ventana de Playwright cerrada limpiamente.
```

### B. Prueba sin red con LIDIANE `01-12` + `llenar_caixa.py` sin cambios + separación `operadora/`
Comando ejecutado:
```powershell
python -u RONALD\_lector_wa\test_offline.py
```
Resultado: **`exit code 0`** (archivos temporales limpiados automáticamente; `cierre_01-12\` solo leído):
- Pruebas unitarias de `comun.py`: **OK** (normalización de grupos, horas 12h/24h, fechas, `data-pre-plain-text`, `estado.json` atómico, deduplicación incremental, detección de Excel/saldos de operadora).
- Conversión simulada `28/11–01/12` (`226` mensajes en `mensajes.jsonl`, adjuntos nombrados `<hora>_<id>.<ext>`) -> `exportar_dia 01-12 LIDIANE`:
  - Exportó **59 mensajes**, **39 adjuntos** (fotos + PDFs) y **omitió 2 `.xlsx` de operadora** (`LIDIANE 301126.xlsx` y `LIDIANE 01.12.2026.xlsx`).
  - Separación verificada: `LIDIANE 01.12.2026.xlsx` y `saldos_operadora.jsonl` guardados en `01-12\operadora\`; **0 archivos `.xlsx`** en `01-12\media\`, en el `.txt` exportado y en el `.zip`.
- Comparación ejecutando `RONALD\_analisis\llenar_caixa.py` **sin modificaciones** contra `LIDIANE 01.12.2026.xlsx` (Sibie):
  - **Original vs Exportado por `exportar_dia.py`: 100 % IDÉNTICOS** en cada cifra:
    - Bloque `2,13`: `8 Pix = 125.000,00 R$`, `9 pedidos`
    - Bloque `2,12`: `2 Pix = 2.800,00 R$`, `2 pedidos`
    - Pedidos acertados: **`11 / 11` (`0` faltantes, `0` sobrantes)**
    - `SD ONTEM (F62)`: **`71.615,02 = 71.615,02`**
    - Total calculado (`F65`): **`181.475,02 = 181.475,02` (`dif 0,00 Bs`)**

---

## 4. Qué falta

- **Escaneo único del QR por Ronald:** cuando Ronald quiera vincular el WhatsApp de la empresa en la ventana propia del lector, ejecutar `python RONALD\_lector_wa\lector_wa.py --una-vuelta` y escanear el QR con el celular de la empresa (una sola vez; luego la sesión queda guardada en `C:\Users\lmigu\brasil_fotos_local\wa_perfil\`).
- Tras el primer escaneo real, hacer una primera pasada `--una-vuelta` sobre 1 o 2 grupos (`--grupos LIDIANE`) para confirmar en vivo los selectores DOM de WhatsApp Web de esa sesión y ajustar cualquier etiqueta si WhatsApp Web cambió algún atributo.
