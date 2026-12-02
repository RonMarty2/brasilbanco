# Resultado · PRUEBA DE FUEGO 01-12 · armar nuestra caja y comparar con Sibie

> Fecha: 01/12/2026 (21:35) · Encargo: `ENCARGOS\cierre_0112_armar_comparar.md` · NADA enviado a ningún grupo; WhatsApp/celular no tocados.
> Tabla completa fila por fila: `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\COMPARACION.md`.

## 1. Cifras comprobadas (17 grupos de `LISTOS.txt`, con PDFs del día desde `_tmp\<GRUPO>.zip`)
- **Pedidos en Bs (`ENVIAMOS` / `ENVIADOS`) acertados:** **65 / 65 (100 %)** en los **11 grupos con Excel de cierre** (`0` faltantes, `0` sobrantes).
- **Saldos IGUALES al centavo (`0,00 Bs`):** **8 / 11** con Excel de cierre + **4** sin movimiento = **12 / 15 comparables**:
  - `LIDIANE`: **11/11** (antes `2/11`), `F62 = 71.615,02 = 71.615,02`, **`F65 = 181.475,02 = 181.475,02` (dif `0,00 Bs`, IGUAL)** tras sumar 2 PDFs de `_tmp\LIDIANE.zip` (`Inter.pdf` `10.000 R$` + `Comprovante_20261130_163048.pdf` `20.000 R$`).
  - `SAMUEL` (`Hoja1`): **16/16**, `F62 = 8.639,65 = 8.639,65`, **`F65 = 8.823,14 = 8.823,14` (dif `0,00 Bs`, IGUAL)** tras sumar 2 PDFs de `_tmp\SAMUEL.zip` (`Comprovante-82.pdf` `1.100 R$` + `sicredi_1796158135026.pdf` `100 R$`).
  - `FERNANDA_MARIA` (`011226.xlsx`): **9/9** (antes `0/9`), 13/13 Pix (`19.765,09 + 1.106`), **`F65 = 0,01 = 0,01` (dif `0,00 Bs`, IGUAL)**.
  - `JOSE_ALBERTO` (`011226.xlsx`): **1/1** (antes `0/1`), 1/1 Pix (`15.000`), **`F65 = 0,00 = 0,00` (dif `0,00 Bs`, IGUAL)**.
  - `SHEILA` (`Hoja1`): **5/5** (antes `1/5`), 5/5 Pix (`8.400`), **total `7,00 = 7,00` (dif `0,00 Bs`, IGUAL)**; confirma causa de `Devemos 7,00`: cliente escribió `1.484` = `700×2,12` con tasa `2,13`.
  - `EDUARDO` (`Hoja1`): **2/2**, 2/2 Pix (`1.790`), **total `0,00 = 0,00` (dif `0,00 Bs`, IGUAL)**.
  - `ANDRE` (`Hoja1`): **1/1**, 1/1 Pix (`479`), **total `0,00 = 0,00` (dif `0,00 Bs`, IGUAL)**.
  - `LAZZARO` (`Hoja1`): **1/1**, 1/1 Pix (`2.749,99`), **total `0,01 = 0,01` (dif `0,00 Bs`, IGUAL)**.
- **Únicos 3 grupos con diferencia (100 % explicados al centavo, 0 errores de Sibie):**
  - `YANAILDE`: **17/17** (antes `11/17`), `22/22` Pix exactos (`121.054,99` a `2,13` + `51.100` a `2,12`) tras sumar 4 PDFs de `_tmp\YANAILDE.zip`, `F62 = 340.987,25 = 340.987,25`, `F65 = 323.306,38 vs 459.198,38` (**dif `−135.892,00 Bs`** = exactamente 39 vouchers BB en efectivo en 14 fotos multi-voucher = `64.100 R$ × 2,12`, comisión `−0,01`).
  - `JAPA` (`Hoja1`): **1/1** (`29.820 Bs`), dif `−29.820,00 Bs` por Pix `14.000 R$` en `<Multimedia omitido>`.
  - `STALIN` (`Hoja1`): **1/1** (`1.099,99 Bs`), dif `−1.100,00 Bs` por Pix `516,43 R$` en `<Multimedia omitido>`.
- **Otros 6 grupos sin Excel de Sibie:** `SARAH` (`112,00 = 112,00`, **IGUAL**), `DANIEL_CHAGAS` (`0 = ✅`, **IGUAL**), `ALEX` (`0 = ✅`, **IGUAL**), `MOHAMED` (`0 = ✅`, **IGUAL**), `REI_DO_CAMBIO` (2 Pix `3.444,11 R$` y 2 pedidos `7.300 Bs`, saldo calc. `87,95`, sin cierre de Sibie aún), `ARTHUR_DOLAR` (opera USD/USDT `5,618`/`5,608`, fuera de CAIXA en Bs).
- **Regla de bajada anotada:** agregada en `ENCARGOS\cierre_0112_bajar_chats.md` (paso 2) para extraer todo archivo nombrado en `(archivo adjunto)` en las líneas del día del `.txt`, sin filtrar PDFs por fecha en el nombre.
- **Integridad de salida:** 16/16 `CAIXA_*_01.12.2026_CIEGAS.xlsx` en `<GRUPO>\nuestra\` verificados con `openpyxl` (0 dañados).

## 2. Arreglos generales en `RONALD\_analisis\llenar_caixa.py`
- **Respaldo previo:** `RONALD\_analisis\llenar_caixa.bak_0112noche.py`.
- **Cambios aplicados (5 mejoras generales + 2 endurecimientos de segunda lectura `20261201-212148_auditoria`):**
  1. `saldo_noche`: acepta `Debemos`/`Devemos` **antes o después** del monto (`Debemos 71.615,02`, `Devemos 181.475,02`, `Devemos 7,00`), usa `numbs(...)` y `.rstrip('.,')`.
  2. `_parse_ped`: acepta sufijos `bs`, `bus` (typo visto en `YANAILDE`: `19.650bus`) y `bol`.
  3. `valor_pix` (Mercado Pago): corrige centavos en superíndice sin coma (`1.99999` → `1.999,99` en `YANAILDE WA0767`; `90145` → `901,45` en `FERNANDA WA0580`), sin tocar enteros redondos ni miles con `000` (verificado en 118 MP de HELIO).
  4. **Bloques sin pedidos en texto:** ya no descarta `PIXB` cuando `bloques` está vacío (arregla `LIDIANE 2,12`, `SHEILA 2,11`, `JOSE_ALBERTO 2,12`, `FERNANDA 2,13/2,12`).
  5. **Comprobantes QR de `PAGAMENTOS 🚀` (`valor_pago_qr`):** si el cliente no escribió todos los pedidos en Bs (`n_txt < len(pag_fotos) * 0.425`) o hubo rechazo (`No va esa cantidad`, como `LIDIANE 100.000 → 6×10.000`) y el `.zip` trae todas las fotos de `PAGAMENTOS 🚀` antes de `encerrando`, lee los pagos reales deduplicados por `Nro[.,]? de transacci[oó60]n` / `Número de comprobante` / fecha del día. No se activa en `HELIO` ni `KARINA`.

## 3. Pruebas de no regresión (antes vs después)
- **HELIO (7 días con fotos completas en `SAAS/comparar.py`, antes → después):** **7/7 idénticos al centavo** (`21.10`: `662,56 → 662,56 CUADRA`; `12.09`: `3.977,58 → 3.977,58 SALDO IGUAL`; `03.09`: `2.770,49 → 2.770,49` y sin `--taxa-ini`: **`2.948,91 = 2.948,91`, 95/95 pedidos**; `31.08`: `3.717,29`; `01.09`: `4.967,04`; `02.09`: `4.290,97`; `11.09`: `6.207,18`).
- **KARINA (7 días, solo texto pedidos):** **463/477 antes → 463/477 después** (0 regresiones).

## 4. Hallazgos y qué falta
1. **Regla confirmada en vivo (`YANAILDE` 01/12):** los **vouchers impresos del Banco do Brasil** (depósito en efectivo a NRK) llevan **−0,01 en la taxa del cliente** (`2,13 → 2,12`, comisión de `0,01`), colocados en un bloque aparte (`G1 = 2,12`, 39 vouchers = `64.100 R$`). Falta agregar a `llenar_caixa.py` un lector de fotos multi-voucher del BB (y su descuento de `−0,01`).
2. **Bajada de chats (otra ventana):** el filtro por `20261201` en el nombre del archivo omitió PDFs del día con otro formato de nombre (`Inter.pdf`, `Comprovante-82.pdf`, `sicredi_*.pdf`, `comprovante2026-12-01_*.pdf`, `comprovante_picpay_PIX_01122026*.pdf`, `Comprovante_20261130_163048.pdf`) que SÍ están en `_tmp\<GRUPO>.zip`. Si el extractor copia todos los archivos nombrados en las líneas del día en el `.txt`, `LIDIANE` y `SAMUEL` pasan directo a **0,00 Bs de diferencia**.
3. **Pendientes de esta noche:** procesar cualquier grupo adicional que entre a `LISTOS.txt` (por ej. `HELIO`, `KARINA`, `MARCOS_MEZA` si se descargan) y el cierre final de `REI_DO_CAMBIO` cuando Sibie publique su Excel.
4. **Entregas agy delegadas y verificadas (4/4):** `20261201-205047_auditoria` (LIDIANE), `20261201-205710_auditoria` (YANAILDE), `20261201-210316_auditoria` (SHEILA/FERNANDA/JOSE_ALBERTO/DANIEL), `20261201-211223_auditoria` (SAMUEL/ARTHUR_DOLAR), `20261201-212148_auditoria` (segunda lectura diff `llenar_caixa.py` + SARAH/ALEX/EDUARDO/ANDRE), `20261201-213026_auditoria` (5 grupos finales). Nota: en todas el muestreo automático de Claude devolvió `SIN JUICIO`, pero cada entrega fue verificada punto por punto contra las salidas de Python y los Excel de Sibie.

## 5. Cierre y entrega de posta (01/12/2026, 22:30)
- Esta ventana se detiene aquí a pedido del copiloto/Ronald (sin nada a medias y sin tareas en segundo plano).
- No se volvió a tocar `RONALD\_analisis\llenar_caixa.py` ni `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\`.
- Los 17 grupos de `LISTOS.txt` hasta `LAZZARO` quedan completos en `cierre_01-12\COMPARACION.md` (`12/15` iguales al centavo, `65/65` pedidos Bs); el resto del cierre queda en manos de la ventana nueva (`ENCARGOS\cierre_0112_terminar_cajas.md`).
