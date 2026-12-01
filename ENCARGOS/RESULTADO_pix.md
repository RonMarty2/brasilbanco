# Resultado · Zona Pix / Abiertos / Fotos (Puntos 1, 2, 4 y 7) — 01-12-2026

> Encargo: `ENCARGOS\retomar_pix_0112.md`. Actualizados: `LO_QUE_FALTA_APRENDER.md` (solo filas 1, 2, 4 y 7, respaldo `bak_0112pix`), `RONALD\COMO_SE_LLENA.md` (entrada `01-12 (17)`, respaldo `bak_0112pix`) y `RETOMAR.md` (respaldo `bak_0112pix`). No se tocó celular, `llenar_caixa.py`, `llenar_cliente.py` ni `SAAS\`.

---

## 1. Qué quedó COMPROBADO (con cifras `x de y`)

### Punto 1 · Pagos en bolivianos (`ENVIAMOS` / columna `P`) — **COMPROBADO (67 de 67 = 100 %)**
- En las **5 planillas de 4 clientes distintos** del 28–30 nov cubiertas por adjuntos en el teléfono (`1.080` imágenes/PDFs procesados por OCR en la semana de muestra 23–30 nov):
  - `KARINA 301126.xlsx` (CAIXA): **36 de 36 (100 %)** 1 a 1 exacto (`57` QR únicos de `PAGAMENTOS 🚀`).
  - `FERNANDA MARIA  301126.xlsx` (CAIXA): **14 de 14 (100 %)** 1 a 1 exacto (`16` QR únicos).
  - `LIDIANE 301126.xlsx` (CAIXA): **13 de 13 (100 %)** 1 a 1 exacto (`18` QR únicos).
  - `YANAILDE 30.11.2026.xlsx` (Hoja1 col `P`): **3 de 3 (100 %)** 1 a 1 exacto (`6` QR únicos).
  - `YANAILDE 28.11.2026.xlsx` (Hoja1 col `P`): **1 de 1 (100 %)** 1 a 1 exacto (`1` QR único).
  - Además (comprobado en la mañana): `JOSE ALBERTO` el 28/11 `08:58` pagó `Bs 375,00` (2 fotos Banco Económico) saldando al centavo `M14 = -375` del 27/11.
- **Reglas confirmadas:**
  1. Todos los pagos en bolivianos salen **100 %** de las fotos de comprobantes QR enviados por `PAGAMENTOS 🚀` (manuales en todas las planillas).
  2. **Banco Económico** se envía duplicado (2 fotos por pago) y debe deduplicarse por `tx_id` / monto+hora.
  3. En reenvíos en lote manda la **fecha impresa en el comprobante**, no la del reenvío.
  4. En el 27/11 temprano el teléfono no guardó adjuntos (`0–3` QRs por chat), por eso la validación cerrada es sobre 28–30 nov.

### Punto 4 · CAIXA de Karina, Lidiane y Fernanda + regla `CAIXA` vs `Hoja1` — **COMPROBADO**
- **`KARINA 301126.xlsx` (CAIXA):** `5` bloques activos (`2,14` → 18/20; `2,135` → 2/2; `2,13` → 3/3; `2,135` → 11/10; `2,13` → 2/1; 2 bloques plantilla vacíos `2,15/1,615`), **36 de 36 (100 %) `ENVIOU`** en OCR del chat (`32/36` ya en `Bass 30-11` al corte), **36 de 36 (100 %) `ENVIAMOS`** en fotos QR, saldo inicial `F62 = 1.486,92` **exacto al centavo** con el chat (`28/11 23:21 Debemos 1.486,92`), `F65 = 477,78`.
  - **Detalle estructural nuevo para el automatizador:** `KARINA 301126.xlsx` viene **corrida 1 columna a la derecha** respecto a la plantilla estándar (`B = taxa`, `C = ENVIOU`, `E = ENVIAMOS`, datos desde **fila 3**); los lectores de CAIXA deben buscar los encabezados `ENVIOU` / `ENVIAMOS` dinámicamente y no por columnas fijas.
- **`LIDIANE 301126.xlsx` (CAIXA):** `2` bloques activos (`2,14` → 5/12; `2,13` → 1/1), **6 de 6 (100 %) `ENVIOU`** en OCR (`5/6` en Bass), **13 de 13 (100 %) `ENVIAMOS`** en fotos QR, saldo inicial `F62 = 72.850,01` y saldo final `F65 = 71.615,02`, **ambos exactos al centavo** con el chat (`28/11 23:36 Debemos 72.850,01` y `30/11 21:56 Debemos 71.615,02`).
- **`FERNANDA MARIA  301126.xlsx` (CAIXA):** `19/19 ENVIOU` (tras regla de superíndices Mercado Pago), `14/14 ENVIAMOS`, `F65 = +0,02`.
- **Regla `CAIXA` vs `Hoja1` comprobada en `101` Excel históricos (`_whatsapp_excel`, 4 clientes):**
  - **`~Karito💗` (`+591 67281404`):** cierra **CAIXA 41 de 41 (100 %)** (`KARINA` 16/16, `LIDIANE` 14/14, `FERNANDA` 11/11), siempre `ddmmyy`, sin `core.xml` (`creator` vacío), pestaña `Planilha1`, `7` bloques, sumas en filas `46` y `49`, y `37 ArrayFormula`.
  - **`Helio` / `Carlos Vargas`:** usan `Hoja1` en clientes clásicos (`37 de 48`: `LIDIANE` 9/9, `YANAILDE` 20/22, `FERNANDA` 6/8), pero en cliente CAIXA habitual como `KARINA` también cierran en `CAIXA` (`7 de 9`).

### Punto 2 · Etiqueta del Bass (de qué cliente es cada Pix) — **COMPROBADO EN VENTANA (94,2 %, precisión 97,3 %)**
- **Días 27/28/30 nov con OCR completo de los 8 chats (6 bajados + `helio.zip` + `daniel.zip`):**
  - **Ventana temporal real cubierta por chat+fotos (`N = 342`):** **`322 de 342 (94,2 %)`**, cobertura `331/342 (96,8 %)`, **precisión `322/331 (97,3 %)`** (sube desde `84,0 %` sin fotos y `87,4 %` sin OCR). Vías ganadoras: `OCR_PIX` `265`, `HIST_PAG` `49`, `TXT_CHAT` `6`, `SUMA_2PIX` `2`.
  - **Todos los Pix de los 8 clientes en 27/28/30 (`N = 484`, incluye 27/11 temprano sin adjuntos):** **`414 de 484 (85,5 %)`**, cobertura `436/484 (90,1 %)`, precisión `95,0 %` (sube desde `71,1 %`):
    - `HELIO`: `247/260 (95,0 %)`, `LIDIANE`: `21/24 (87,5 %)` (antes `9,1 %`), `KARINA`: `101/122 (82,8 %)`, `DANIEL CHAGAS`: `8/11 (72,7 %)`, `FERNANDA`: `26/38 (68,4 %)` (antes `47,6 %`), `YANAILDE`: `8/13 (61,5 %)` (antes `37,5 %`), `JOSE ALBERTO`: `1/2`, `MARCOS MEZA`: `2/14`.
- **Todo noviembre estrictamente causal (sin ver futuro ni ningún chat, `N = 8.136` filas etiquetadas):**
  - Solo historial de noviembre: `3.506 de 8.136 (43,1 %)` (cobertura `4.154`, precisión `84,4 %`).
  - **Sumando `Bass ago–oct` (`10.283` filas):** sube a **`4.643 de 8.136 (57,1 %)`** (`+14,0 pp`, cobertura `5.575 = 68,5 %`, precisión `83,3 %`).
- **Por qué queda `5,8 %` (`20/342`) sin acertar en ventana:** pagadores nuevos sin comprobante legible al corte de descarga del Bass o montos comunes compartidos con otros grupos de los ~62 clientes cuyo chat no tenemos exportado (por eso en `TOTAL 996` de todos los clientes un `OCR_PIX` sin pagador fuerte nunca debe pisar un historial firme `HIST_PAG` de otro cliente).

### Punto 7 · Pix «abiertos» y «verif» — **COMPROBADO EN ARCHIVOS**
- **Chats `.txt` (`8` chats, `43.559` líneas; `20261201-161225_auditoria`):** *abierto* = Pix sin cobrar que pasa al día siguiente a la 1.ª cotización (`Yanailde 9/10 22:44`, `Lidiane 26/10 17:13`); `Nicol`/`Romer` revisan `abiertos` para descartar pagos viejos.
- **`abiertos` históricos ago–oct (`41` snapshots vs `33` Bass históricos):** de **`815`** registros que desaparecen de `abiertos`:
  - **`213 de 815 (26,1 %)`** aparecen con etiqueta de cliente en `Bass` (mediana **2 días**, rango **0–14 días** en `211/212`; el único `-18` es un archivo mal fechado `BASS 09-08-26.xlsx` que en realidad corresponde a `09/09`, `+12 días`).
  - **`227 de 815 (27,9 %)`** aparecen como `verif` o etiqueta interna (**`440 de 815 = 54,0 %`** explicados solo con los 33 Bass disponibles).
- **`abiertos noviembre.xlsx` (`255` válidos):** `32` exactos + `14/216` difusos pasan a etiqueta de cliente (`46/255 = 18,0 %`), `104/216` son pagadores repetidos de clientes en nov (`smk: 32`, `arthur d: 10`, `yanailde: 10`, `samuel: 7`), `12/216` aparecen en los 8 chats (`±2 días`) y `31/216` en las 14 planillas de clientes (`±2 días`, columna `REALES`).
- **`verif` noviembre (`366` filas Bass + `66` BB):** son bloques de revisión por lotes (en `bass 24-11.xlsx`, `156` filas `verif 24-11` = `76 izq` en `mt brito`/`nrk` + `80 der` copiadas en `nexus` de días `13–23/11`). `100/366` comparten pagador con clientes (`marco d/dolar: 69`, `arthur d: 24`), `22/366` coinciden por monto (`±2d`) en las 14 planillas (`17/366` por `monto×tasa`), `3/66` en BB, y **`0`** pasan a etiqueta cliente en noviembre.

---

## 2. Qué queda pendiente y por qué

1. **Única duda operativa del negocio en `SIN DATOS` (Punto 7):** confirmar con la empresa qué destino final tiene un pago marcado `verif <fecha>` (¿se devolvió, ya se pagó fuera de hoja o sigue en revisión?). Ya agotamos los archivos y chats; queda anotada para preguntar junto con el resto solo si hace falta.
2. **Estado de los 2 scripts de análisis (candado respetado):**
   - `delegar\_TRABAJO_AGY\20261201-162257_codigo\copia\_analisis\pix_abiertos_verif.py` (verificado `[codigo 0]`, detalle en `%TEMP%\pix_abiertos_verif_detalle.txt`).
   - `delegar\_TRABAJO_AGY\20261201-163235_codigo\copia\_analisis\pix_fotos_p124.py` (verificado `[codigo 0]` en corrida completa de `1.080` archivos, detalle en `%TEMP%\pix_fotos_p124_detalle.txt` y `%TEMP%\pix_fotos_p124.json`).
   - Ambos quedaron en sus carpetas de `delegar\_TRABAJO_AGY\` **sin aplicar** a `RONALD\_analisis\` porque el muestreo automático de Claude en `metricas.py` devolvió `SIN JUICIO` (CLI de Claude sin respuesta en RONMARTY), por lo que se respetó el candado de `aplicar.py` sin saltarlo. Cuando vuelva el muestreo de Claude se pueden aplicar en 1 minuto.

---

## En simple
Ya quedaron comprobados los 4 puntos que faltaban de esta zona:
1. **De dónde salen los pagos en bolivianos:** el **100 % (67 de 67)** en Karina, Lidiane, Fernanda y Yanailde salen uno a uno de las fotos de comprobantes QR que manda `PAGAMENTOS 🚀`.
2. **De quién es cada Pix del banco:** combinando las fotos de comprobantes con quién pagó antes, acertamos **94 de cada 100** (`322/342`, con `97,3 %` de precisión) en los días con chat completo, y solo mirando meses anteriores sin leer ningún chat ya acertamos más de la mitad (`57 %`).
3. **Cómo funciona la CAIXA de otros clientes:** Karina y Lidiane siguen exactamente la misma lógica que Helio y Fernanda (sus saldos del Excel coinciden al centavo con los del chat), y quedó confirmado al **100 % (`41 de 41`)** que cuando cierra `~Karito💗` siempre usa el formato CAIXA (con el detalle de que el Excel de Karina viene corrido una columna a la derecha).
4. **Qué pasa con los pagos «abiertos» y «verif»:** en meses anteriores, más de la mitad de los pagos que salen de «abiertos» terminan asignados a un cliente (normalmente en **2 días**) o marcados como «verif» en lotes de revisión. Lo único que no dicen los archivos —y queda anotado por si luego se pregunta a la empresa— es qué hacen al final con los marcados «verif».
