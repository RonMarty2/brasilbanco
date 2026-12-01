# Resultado · Ventana de código (programa de CAIXA) · 01-12-2026

Retomado desde el relevo `C:\Users\lmigu\SynologyDrive\_AGENTES_CENTRAL\relevos\a4f1ee05.md` (ventana 3 de esta cadena). Zona tocada: solo `RONALD\_analisis\llenar_caixa.py` (con respaldo `RONALD\_analisis\llenar_caixa.bak_0112l.py`), más anotación en `RONALD\COMO_SE_LLENA.md` y `.claude\skills\caixa-diaria\SKILL.md`. No se tocaron `SAAS\comparar.py`, `llenar_cliente.py` ni la guía (`EL_NEGOCIO_*`).

## 1. Cambio realizado en `llenar_caixa.py`
- **Respaldo antes del cambio:** `RONALD\_analisis\llenar_caixa.bak_0112l.py` (CRLF conservado: 281 CRLF, 0 LF sueltos).
- **Qué lee ahora:** el precio de la mañana (la marca `❌\s*(\d[.,]\d+)\s*❌` dentro del saludo «Bom dia» de `PAGAMENTOS` del día, **antes** del primer pedido). `msgs` queda intacto (solo 1.ª línea) para no arrastrar líneas de continuación al resto del día.
- **Orden de prioridad implementado:**
  1. `--taxa-ini` del operador (siempre manda, por ejemplo desde `SAAS\comparar.py`).
  2. Precio de la mañana en el saludo «Bom dia» de `PAGAMENTOS` antes del primer pedido (`Taxa al arrancar leída del saludo de la mañana: ...`).
  3. Regla anterior (`precio del cliente + 0,01` o última tasa de ayer), siempre marcada **`POR CONFIRMAR`** y pidiendo `--taxa-ini`.
- **Segunda lectura agy:** `20261201-115059_auditoria` (Hydrogen Medium, `--solo-texto`, veredicto **ACEPTADO**). Detectó 3 bordes reales que quedaron endurecidos en `llenar_caixa.py`: línea vacía tras limpiar `<Se editó este mensaje.>`, `❌` en 1.ª línea con texto delante y mensaje editado al buscar la última tasa de ayer.

## 2. Medición antes vs. después en las 18 cajas de Helio
Comando medido (sin `--taxa-ini`, con `--sd-ontem real`):
`python llenar_caixa.py "HELIO - NC VARGAS.txt" dd/mm/2026 --chatpix ../_zip_helio/helio.zip --real "HELIO dd.mm.2026.xlsx" --sd-ontem real`

| Día | A1 real | Antes (`bak_0112l`) | Después (`llenar_caixa.py`) | Fuente después | F65 real | Calc antes | Calc después | Dif. después |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| 19.08 | 2,22 | 2,19 | **2,22** (OK) | Saludo «Bom dia» | 1.041,01 | -82.564,07 | -82.469,84 | -83.510,85 |
| 21.08 | 2,21 | 2,22 | 2,22 | POR CONFIRMAR (sin saludo) | 1.499,64 | -11.945,36 | -11.945,36 | -13.445,00 |
| 28.08 | 2,29 | 2,295 | 2,295 | POR CONFIRMAR (sin saludo) | 3.815,79 | -81.051,50 | -81.051,50 | -84.867,29 |
| 31.08 | 2,28 | 2,26 | **2,28** (OK) | Saludo «Bom dia» | 4.298,29 | 12.802,92 | 13.004,29 | +8.706,00 |
| 01.09 | 2,29 | 2,29 | **2,29** (OK) | Saludo «Bom dia» | 5.940,98 | 4.967,04 | 4.967,04 | -973,94 |
| 02.09 | 2,34 | 2,34 | **2,34** (OK) | Saludo «Bom dia» | 2.945,66 | 4.290,97 | 4.290,97 | +1.345,31 |
| **03.09** | **2,4** | 2,4 | **2,405** (*) | **Saludo «Bom dia»** | **2.948,91** | 3.770,49 | **3.948,91** | **+1.000,00** |
| 07.09 | 2,37 | 2,38 | **2,37** (OK) | Saludo «Bom dia» | 2.178,22 | -54.333,09 | -54.438,42 | -56.616,64 |
| 08.09 | 2,41 | 2,41 | **2,41** (OK) | Saludo «Bom dia» | 6.337,13 | -81.692,52 | -81.692,52 | -88.029,65 |
| 10.09 | 2,29 | 2,34 | **2,29** (OK) | Saludo «Bom dia» | 5.987,03 | -3.362,88 | -3.428,70 | -9.415,73 |
| 11.09 | 2,265 | 2,26 | **2,265** (OK) | Saludo «Bom dia» | 3.724,71 | 6.185,37 | 6.207,18 | +2.482,47 |
| **12.09** | **2,2** | 2,2 | **2,2** (OK) | Saludo «Bom dia» | **3.977,58** | **3.977,58** | **3.977,58** | **0,00** |
| 30.09 | 2,28 | 2,31 | 2,31 | POR CONFIRMAR (sin saludo) | 121,35 | -50.437,85 | -50.437,85 | -50.559,20 |
| 01.10 | 2,29 | 2,29 | **2,29** (OK) | Saludo «Bom dia» | 1.090,08 | -131.374,58 | -131.374,58 | -132.464,66 |
| 10.10 | 2,33 | 2,34 | **2,33** (OK) | Saludo «Bom dia» | 1.286,74 | -103.047,68 | -103.047,68 | -104.334,42 |
| 20.10 | 2,34 | 2,3 | 2,3 | POR CONFIRMAR (sin saludo) | 155,29 | -30.654,90 | -30.654,90 | -30.810,19 |
| **21.10** | **2,34** | 2,34 | **2,34** (OK) | Saludo «Bom dia» | **662,56** | **662,56** | **662,56** | **0,00** |
| 27.10 | 2,25 | 2,21 | **2,25** (OK) | Saludo «Bom dia» | 1.580,08 | -14.976,86 | -14.976,86 | -16.556,94 |

- **Resumen 18 cajas (sin `--taxa-ini`):**
  - Coincidencia con celda `A1`: **7/18 → 13/18**.
  - Leídas del saludo «Bom dia»: **0/18 → 14/18**.
  - Sin saludo antes del primer pedido (`21.08`, `28.08`, `30.09`, `20.10`): **4/18** quedan marcadas `POR CONFIRMAR` pidiendo `--taxa-ini`.
  - Comprobado también en otro cliente (`KARINA 19.08.2026`): lee `2,22` del saludo = `A1` real.

## 3. Hallazgo clave COMPROBADO en `HELIO 03.09` (14 de 14 saludos exactos)
(*) En `03.09` el saludo «Bom dia» **no era una excepción**: el saludo dice `❌2,405❌` y esa **sí** fue la tasa real de la mañana. Quien llenó el Excel solo puso la columna `2,4` en `A1` y las dos columnas de `2,405` en `G1` y `M1`.
- Al correr `03.09` con `2,405` del saludo (sin `--taxa-ini real`):
  - **Pix:** **93/93 exactos** (`solo_t=[]`, `solo_p=[]`, `otra_tasa=[]`).
  - **Pedidos:** **94/95 exactos en su tasa** (`solo_t=[(2.405, 1000)]`, `solo_p=[]`, `otra_tasa=[]`).
  - **Saldo:** `3.948,91` vs. real `2.948,91` → diferencia **`+1.000,00` exactos al centavo** (= el único pedido de `1.000 Bs` que no aparece en el chat).
- Las 36 diferencias de pedidos y 35 de Pix en «otra tasa» que se veían antes en `03.09` ocurrían solo porque `--taxa-ini real` imponía `A1 = 2,4` sobre el `2,405` del saludo.
- **Resultado:** los **14 de 14** saludos «Bom dia» con `❌` aciertan la tasa real de la mañana (**100 %**).

## 4. Verificación de no regresión
- **`SAAS\comparar.py`** (sigue pasando `--taxa-ini real` para no afectar días sin saludo):
  - `HELIO 21.10.2026`: `Tu saldo 662,56 | programa 662,56 | CUADRA` (igual).
  - `HELIO 12.09.2026`: `Tu saldo 3.977,58 | programa 3.977,58 | SALDO IGUAL, REVISAR: hay líneas distintas` (igual).
- **Prueba `--taxa-ini real` en 7 días completos** (`21.10`, `12.09`, `03.09`, `02.09`, `11.09`, `31.08`, `01.09`): total calculado **idéntico al centavo** entre `bak_0112l` y la versión actual en los 7 días.

## 5. Pendientes / siguiente paso sugerido (zona código)
1. `SAAS\comparar.py`: dejar `--taxa-ini real` como hoy, y valorar mostrar un aviso visual cuando `g['taxa_manana']` exista y difiera de `A1` (caso `03.09`).
2. Investigar las diferencias que quedan en días con fotos completas: `02.09` (3 pedidos y 1 Pix solo en la real; 1 y 1 solo en el programa; 2 en otra tasa), `01.09` y `31.08`.

---

## 6. Cierre de puntos 6 y 12 de `LO_QUE_FALTA_APRENDER.md` (01-12, re-medido y corregido tras auditoría del taller)

Scripts reproducibles: `RONALD\_analisis\investigar_p6.py` y `RONALD\_analisis\investigar_p12.py`. Medido sobre los **7 días de Helio con fotos completas** en `helio.zip` (`31.08`, `01.09`, `02.09`, `03.09`, `11.09`, `12.09`, `21.10`).

### Punto 6 — Pedidos «ausentes del chat» (**COMPROBADO 10/13** + **2/13 SUPOSICIÓN** + **1/13 SIN DATOS**)
- **Caso aparte (`01.09`):** tenía 54 pedidos y 51 Pix faltantes porque el chat exportado tiene un **hueco de 4 h 29 min** (`11:07 → 15:36`, 0 mensajes, donde ocurrieron 3 cambios de tasa `2,295 / 2,30 / 2,305`). Es chat incompleto, no pedidos de otra fuente.
- **6 días con chat completo (`508` pedidos reales → `13` faltantes antes de leer pie de foto):**

| Causa | Cant. | Casos medidos | Estado |
|---|---:|---|---|
| **Pie de foto (2.ª línea de imagen QR)** que el programa descartaba | **5/13** | `03.09`: `1000` (`11:20 WA0505.jpg\n1000`); `31.08`: `4410`×2, `25`, `100` (`11:02` ×3, `13:52` ×1, además impresos en el QR) | **COMPROBADO** (ya recuperado en `llenar_caixa.py`) |
| **Monto solo dentro de la imagen QR** (sin texto) | **2/13** | `11.09`: `160` (`10:49 WA0426.jpg`, `160.00 BOB`) y `500` (`10:51 WA0125.jpg`, `BNB Bs.500.00`) | **COMPROBADO** (en el chat, vía OCR de QR) |
| **Corrección del QR o suma de 2 pedidos** | **2/13** | `02.09`: `920` (Brito escribió `921,06` pero el QR universitario era `920`); `12.09`: `3613,5` (`3504 + 109,5`) | **COMPROBADO** |
| **Ajuste manual por error de pago de QR** | **1/13** | `31.08`: 2.º `100` (entre `908` y `126,98`, charla 11:18–11:20: *«Leyo el otro Qr / habían mandado mas»*) | **COMPROBADO** (decisión del operador) |
| **Mensaje eliminado justo en esa fila** | **2/13** | `11.09`: 2.º `1949,1` (entre `87,6` y `2847`, 3 `Se eliminó este mensaje.` a las 18:35); `02.09`: `400` (`16:58` QR + eliminado) | **SUPOSICIÓN** (el contenido eliminado no se puede leer) |
| **No aparece en chat, otros chats, Bass ni BB** | **1/13** | `02.09`: `2.291,94` (= `963 R$ × 2,38`, par del Pix `963 R$` que tampoco está en `helio.zip`, `bass 02-09-26.xlsx` ni `BANCO DE BRASIL SEPTIEMBRE`) | **SIN DATOS** |

### Punto 12 — Qué precio le toca a cada Pix cuando cambia la tasa en el día (**COMPROBADO** por fórmula real + emparejamiento por archivo y fila)
- **Fórmula real verificada en 6/6 Excel:** el 100 % de los bloques calcula `=SUM(ENVIOU)*taxa_col` (no hay tasa por fila); la columna `taxa_col` (`A1`, `G1`, …) es lo que NC Vargas le acredita a Helio por cada Pix de ese bloque.
- **Razón por fila `ENVIAMOS / ENVIOU`:** es el **precio minorista de Helio a su cliente final**, NO la tasa de NC Vargas (`274/305` = `taxa_col` sin medio centavo − `0,01`; `6/305` = `taxa_col`; `25/305` otros casos como `12.09 S3–S7`, donde Helio cobró `2,21` pero NC Vargas le pagó la nueva tasa `2,24`, o `11.09 AE4` `2000→4400 = 2,20` a las `13:44`, que ya era `2,21 − 0,01` antes del aviso `❌2,20❌`).
- **Emparejando los `500` Pix presentes en el chat (de `502` reales) por archivo exacto y fila (`investigar_p12.py`):**

| Día | Pix emparejados | A: hora mensaje chat vs `❌` | B: hora bancaria válida (−1 h BR→BO) vs `❌` | Decisivos donde A ≠ B |
|---|---:|---:|---:|---|
| 31.08 | 84 / 84 | **84 / 84** (100 %) | 79 / 84 (94,0 %) | 5 → gana **A 5/5** |
| 02.09 | 112 / 113 | **112 / 112** (100 %) | 107 / 112 (95,5 %) | 5 → gana **A 5/5** |
| 03.09 | 93 / 93 | **93 / 93** (100 %) | 91 / 93 (97,8 %) | 2 → gana **A 2/2** |
| 11.09 | 71 / 72 | **67 / 71** (94,4 %) | 63 / 71 (88,7 %) | 6 → gana **A 5/6**, B 1/6 |
| 12.09 | 72 / 72 | **72 / 72** (100 %) | 71 / 72 (98,6 %) | 1 → gana **A 1/1** |
| 21.10 | 68 / 68 | **68 / 68** (100 %) | 66 / 68 (97,1 %) | 2 → gana **A 2/2** |
| **Total 6 días** | **500 / 502** | **496 / 500 (99,2 %)** | **477 / 500 (95,4 %)** | **21 → gana A 20/21 (95,2 %)** |

- **Regla comprobada:** manda la **hora en que el cliente envía el comprobante en el chat** frente al último `❌` de PAGAMENTOS (gana 20 de 21 veces cuando discrepa de la hora del comprobante bancario).
- **Únicas 4 excepciones (`0,8 %`, todas el `11.09` en bloque `AE1 = 2,21` tras `❌2,20❌` a las `13:52`, donde `2,20` era la tasa NUEVA de NC Vargas y el precio de Helio para `2,21`):**
  - `AE6`: `150 → 330` (ratio `2,20`), `IMG-20260911-WA0278.jpg`, chat `13:58`, comp. `14:51:31 BR` (= `13:51:31 BO`, 29 s antes de `❌2,20❌`).
  - `AE7`: `1200 → 2640` (ratio `2,20`), `IMG-20260911-WA0283.jpg`, chat `13:59`, comp. `14:56:51 BR`.
  - `AE8`: `200 → 438` (ratio `2,19`, ya precio de Helio para la nueva `2,20`), `IMG-20260911-WA0315.jpg`, chat `14:06`, comp. `15:05:57 BR`.
  - `AE9`: `11000 → 24255` (ratio `2,205`), `IMG-20260911-WA0594.jpg`, chat `15:00`, comp. `15:59:31 BR` (operación grande dejada en `2,21`).

---

## 7. Mejora en `llenar_caixa.py` (pie de foto de QR) y aviso en `SAAS\comparar.py` (01-12 ~13:04)

- **Respaldos:** `RONALD\_analisis\llenar_caixa.bak_0112m.py` (CRLF conservado: 299 CRLF, 0 LF) y `SAAS\comparar.bak_0112c.py`.
- **Auditoría agy previa:** `20261201-125749_auditoria` (Gemini 4 Hydrogen Medium, `--solo-texto`, veredicto **ACEPTADO** tras muestreo aprobado).
- **Qué hace `llenar_caixa.py` ahora:** en mensajes con adjunto `(archivo adjunto)` que traen pie de foto (líneas 2+), lee el pedido en Bs (`N`, `Nbs`, `preciso de N`, `a x p = b`) **SOLO si el archivo está en el `.zip` y NO es un comprobante Pix (`valor_pix(fn) is None`)**. Comprobado en 18 cajas de Helio que los comprobantes Pix a veces traen el monto en R$ en el pie (`02.09 WA1040=70`, `11.09 WA0131=115,00`, `01.10 WA0194=250`) y se filtran con 0 falsos positivos.
- **Medición antes (`bak_0112m`) → después en las 18 cajas de Helio (sin `--taxa-ini`, con `--sd-ontem real`):**
  - **`HELIO 03.09`:** `94 → 95/95` pedidos exactos, `93/93` Pix exactos, saldo `3.948,91 → 2.948,91` vs. real `2.948,91` (**diferencia `0,00` EXACTO al centavo**; ya son **3 días exactos al centavo**: `03.09`, `12.09`, `21.10`).
  - **`HELIO 31.08`:** `83 → 87` pedidos (+4 recuperados: `4410`×2, `25`, `100`), diferencia `+8.706,00 → -239,00`.
  - **Resto de los 16 días:** **0 cambios / 0 regresiones al centavo** (incluyendo `02.09`, `11.09`, `01.10`, `12.09` y `21.10`).
- **Aviso visual en `SAAS\comparar.py`:** sin cambiar `--taxa-ini real`, `cuadra` ni `pegas`, muestra una alerta amarilla (`<p class="ojo">`) cuando `g['taxa_manana']` (del saludo «Bom dia») difiere numéricamente de la celda `A1` de la caja real. Verificado en `21.10` (`CUADRA`, sin aviso), `12.09` (`SALDO IGUAL, REVISAR`, sin aviso) y `03.09` (muestra aviso `2,405` vs `2,4`, y el pedido `1.000 Bs` ya no falta).
