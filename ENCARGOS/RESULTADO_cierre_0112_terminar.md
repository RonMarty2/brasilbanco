# Resultado · Cierre 01/12/2026 (prueba de fuego completa · 24 grupos)

> Fecha: 01/12/2026 (23:24, cierre definitivo) · Carpeta: `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\`
> Motor: `RONALD\_analisis\llenar_caixa.py` (respaldos: `llenar_caixa.bak_0112noche.py`, `llenar_caixa.bak_0112c.py`).
> Todas las cajas se armaron **100 % a ciegas** (sin mirar `sibie\`), incluyendo todos los PDFs del `01/12` desde `_tmp\<GRUPO>.zip` y recalculadas con **LibreOffice headless**. **NADA se envió a ningún grupo.**

## Balance global (24 grupos de `LISTOS.txt`)

- **21 de 21 grupos comparables con datos completos: IGUALES al centavo (`0,00 Bs` de diferencia) — 100 %.**
  - **14 / 14 con Excel de cierre de Sibie:** `LIDIANE`, `SAMUEL`, `FERNANDA_MARIA`, `JOSE_ALBERTO`, `SHEILA`, `EDUARDO`, `ANDRE`, `LAZZARO`, `YANAILDE`, `REI_DO_CAMBIO`, `ADRIANO`, `ORION`, `RICHARD`, `KARINA`.
  - **7 / 7 sin movimientos hoy:** `SARAH` (arrastra `112,00` exacto), `DANIEL_CHAGAS`, `ALEX`, `MOHAMED`, `FERNANDA`, `MARCE`, `RAFAELLY`.
- **2 grupos `POR CONFIRMAR` por dato faltante de exportación (`<Multimedia omitido>`):**
  - `JAPA`: pagos QR `1/1` (`29.820,00 Bs`) exactos; falta el comprobante Pix de `14.000 R$` (`+591 67771753`, `10:42` y `10:49` ×2).
  - `STALIN`: pagos QR `1/1` (`1.099,99 Bs`) exactos; falta el comprobante Pix de `516,43 R$` (`+55 65 9958-7055`, `16:39`).
  - Ninguno de los dos archivos existe en `_tmp\`, `RONALD\_whatsapp_img\`, `chats_con_fotos\` ni carpetas locales. El programa avisa explícitamente `POR CONFIRMAR` con hora y autor (nunca inventa cifras).
- **1 grupo `NO APLICA`:** `ARTHUR_DOLAR` (opera en USD/USDT `5,618`/`5,608`, sin CAIXA en Bs).
- **Pedidos en Bs acertados:** **100 % exacto en importe en los 16 grupos con Excel de cierre** (`155/156` filas; única partición en `KARINA`: 1 pedido de `316,50 Bs` registrado por Sibie en `31,26 + 285,24 = 316,50 Bs`). **0 errores de nuestro motor** sobre datos completos y **0 errores de Sibie**.
- **Prueba sin regresión (12 grupos previos):** **12 / 12 en `0,00 Bs` exacto** tras agregar los cambios de `YANAILDE` y `JAPA/STALIN` (recalculados con LibreOffice headless).

## Qué aprendió el programa (`llenar_caixa.py`) en este cierre

1. **Vouchers impresos del Banco do Brasil en efectivo (`es_voucher_bb`, `valores_voucher_bb`):**
   - Detecta fotos con `BANCO DO BRASIL` + `DEPOSITO`/`EM DINHEIRO`/`NR. DOCUMENTO` (sin `Pix`), auto-rota (`0/90/-90/180`), empareja cada `NR. DOCUMENTO` con su monto debajo, deduplica por `NR. DOCUMENTO` y los ubica en un **bloque aparte a `taxa − 0,01`** justo después del bloque en que llegaron (caché `<foto>#BB` en `_ocr_chat.csv`).
   - Resultado en **`YANAILDE`**: **`−135.892,00 → 0,00 Bs`** exacto al 4.º decimal (`459.198,3787 = 459.198,3787`): `A1=2,13` (`15/15` Pix `121.054,99` | `13/13` QR `298.810`), `G1=2,12` (`39/39` vouchers BB = `64.100,00 R$` | `0/0`), `M1=2,12` (`7/7` Pix `51.100` | `4/4` QR `85.050`).
2. **Aviso explícito `POR CONFIRMAR` para `<Multimedia omitido>`:**
   - Cuando un cliente envía `<Multimedia omitido>` en la exportación, `llenar_caixa.py` emite `AVISO POR CONFIRMAR: cliente (<autor>) envió <Multimedia omitido> a las <hora> (bloque <taxa>) — falta archivo en la exportación` sin inventar el monto (`JAPA` y `STALIN`).
3. **Inclusión completa de PDFs del día desde `_tmp\<GRUPO>.zip`:**
   - El filtro por nombre de archivo omitía PDFs sin fecha en el nombre (`Inter.pdf`, `Comprovante-82.pdf`, `sicredi_*.pdf`, `2026-12-01_*.pdf`, los 16 PDFs de `KARINA`, etc.). Leer todos los adjuntos citados en el chat del día dejó `LIDIANE`, `SAMUEL`, `YANAILDE`, `RICHARD` y `KARINA` en `0,00 Bs`.
4. **Notas técnicas útiles para el comparador y el SaaS:**
   - `KARINA 011226.xlsx` (Sibie) viene desplazado **1 columna a la derecha** (taxas en `B1/H1/N1`, totales en `G59/G62/G65` en lugar de `F59/F62/F65`).
   - En `KARINA`, 86 capturas 4K (`2160×3840`) ralentizan RapidOCR en CPU; limitar el tamaño temporal a máx. `1600 px` al hacer OCR acelera mucho sin pérdida de exactitud (`78/78` Pix).

## Verificación de los 3 bloques clave de esta fase

### A. 7 grupos nuevos (puntos 1 y 4) + `REI_DO_CAMBIO` — 8/8 IGUALES (`0,00 Bs`)
| Grupo | Formato Sibie | Pedidos x/y vs Sibie | F62 (ayer) Nuestro vs Sibie | F65 (final) Nuestro vs Sibie | Dif (Bs) | Estado |
|---|---|---:|---:|---:|---:|---|
| **ADRIANO** | Hoja1 | **1/1** | 0,00 vs 0,00 | **0,00 vs 0,00** (`M14=0`) | **0,00** | **IGUAL** |
| **FERNANDA** | SIN_XLSX | **0/0** | vacío vs 0,00 | **0,00 vs 0,00** (`✅`) | **0,00** | **IGUAL** |
| **KARINA** | CAIXA (`011226`, cols +1) | **77/78** (suma 100 %) | 477,78 vs 477,78 | **1.219,62 vs 1.219,62** (`G65=1.219,617`) | **0,00** | **IGUAL** |
| **MARCE** | SIN_XLSX | **0/0** | vacío vs 0,00 | **0,00 vs 0,00** (sin cierre) | **0,00** | **IGUAL** |
| **ORION** | Hoja1 | **5/5** | 1.854,47 vs 1.854,47 | **703,47 vs 703,47** (`M14=1.151`) | **0,00** | **IGUAL** |
| **RAFAELLY** | SIN_XLSX | **0/0** | vacío vs 0,00 | **0,00 vs 0,00** (`✅`) | **0,00** | **IGUAL** |
| **RICHARD** | Hoja1 | **5/5** | 0,00 vs 0,00 | **0,00 vs 0,00** (`M14=0`) | **0,00** | **IGUAL** |
| **REI_DO_CAMBIO** | Hoja1 | **2/2** | 52,00 vs 52,00 | **87,95 vs 87,95** (`M14=-35,95`) | **0,00** | **IGUAL** |

### B. `YANAILDE`, `JAPA` y `STALIN` (puntos 2 y 3)
| Grupo | Formato Sibie | Pedidos x/y | F65 Nuestro vs Sibie | Dif (Bs) | Estado | Detalle |
|---|---|---:|---:|---:|---|---|
| **YANAILDE** | CAIXA | **17/17** | **459.198,38 vs 459.198,38** | **0,00** | **IGUAL** | 3/3 bloques idénticos al 4.º decimal (`459.198,3787`), 39/39 vouchers BB = `64.100 R$` a `2,12` |
| **JAPA** | Hoja1 | **1/1** | −29.820,00 vs 0,00 | −29.820,00 | **POR CONFIRMAR** | `<Multimedia omitido>` `+591 67771753` `10:42` y `10:49` ×2 (falta Pix `14.000 R$`) |
| **STALIN** | Hoja1 | **1/1** | −1.099,99 vs 0,01 | −1.100,00 | **POR CONFIRMAR** | `<Multimedia omitido>` `+55 65 9958-7055` `16:39` (falta Pix `516,43 R$`) |

### C. Prueba sin regresión (punto 5 · 12 grupos previos recalculados con LibreOffice headless)
**12 / 12 IGUALES (`0,00 Bs`):** `LIDIANE` (`181.475,02`), `SAMUEL` (`8.823,14`), `FERNANDA_MARIA` (`0,01`), `JOSE_ALBERTO` (`0,00`), `SHEILA` (`7,00`), `EDUARDO` (`0,00`), `ANDRE` (`0,00`), `LAZZARO` (`0,01`), `SARAH` (`112,00`), `DANIEL_CHAGAS` (`0,00`), `ALEX` (`0,00`), `MOHAMED` (`0,00`).

## Auditorías agy verificadas y aceptadas
- `20261201-223603_auditoria` (`ACEPTADO`): inventario 14 fotos BB de `YANAILDE` (39 vouchers = `64.100 R$`).
- `20261201-224444_auditoria` (`ACEPTADO`): lectura a ciegas de 399 mensajes de `KARINA`.
- `20261201-230725_auditoria` (`ACEPTADO`): cotejo a ciegas `KARINA` Nuestro vs Sibie (`0,00 Bs`).
- `20261201-232051_auditoria` (`ACEPTADO`): auditoría bloque por bloque de `YANAILDE` (`0,00 Bs`) y líneas exactas `<Multimedia omitido>` de `JAPA` y `STALIN`.
- Detalle completo fila a fila en `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\COMPARACION.md`.
