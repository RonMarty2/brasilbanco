# RESULTADO · YANAILDE vouchers Banco do Brasil · 01-12 (~23:05)
Prueba de fuego: NADA se envió a ningún grupo; no se tocó WhatsApp, celular ni Chrome.
Totales leídos RECALCULADOS con LibreOffice headless (`soffice --convert-to xlsx`), no con openpyxl data_only.

## YANAILDE: antes / después
| | F59 | F62 | F65 | Dif vs Sibie |
|---|---:|---:|---:|---:|
| Antes (COMPARACION.md, 21:39) | — | 340.987,25 | 323.306,38 | **−135.892,00** |
| Después (`YANAILDE\nuestra_reg\CAIXA_YANAILDE_01.12.2026_CIEGAS.xlsx`) | 118.211,13 | 340.987,25 | **459.198,38** | **0,00** |
| Sibie (`YANAILDE\sibie\YANAILDE 01.12.2026.xlsx`) | 118.211,13 | 340.987,25 | 459.198,38 | — |

Bloque por bloque, valor por valor, igual a Sibie:
- A 2,13: 15 Pix = 121.054,99 R$ · 13 pagos = 298.810,00 Bs
- G 2,12 **voucher BB**: 39 vouchers = 64.100,00 R$ (los mismos 39 montos que Sibie: 10, 10, 55, 100, 300, 310, 710, 1630 … 21 × 2000) · 0 pagos
- M 2,12: 7 Pix = 51.100,00 R$ · 4 pagos = 85.050,00 Bs

Signo comprobado: el bloque de vouchers va a **taxa − 0,01** (2,13 → 2,12). Lectura en frío (borrando la caché `#BB`): mismo resultado, ~3,5 min para las 14 fotos. Ningún voucher quedó POR CONFIRMAR (si quedara uno ilegible, el programa lo avisa con foto y nº de documento, sin inventar monto).

## Sin regresión (salidas en `<GRUPO>\nuestra_reg\`, comparadas con `<GRUPO>\nuestra\` hechas antes del cambio)
| Grupo | F65 nuestra (antes) | F65 nuestra_reg (ahora) | Igual |
|---|---:|---:|---|
| LIDIANE | 181.475,02 | 181.475,02 | sí |
| SAMUEL | 8.823,14 | 8.823,14 | sí |
| FERNANDA_MARIA | 0,0117 | 0,0117 | sí |
| JOSE_ALBERTO | 0 | 0 | sí |
| SHEILA | 7 | 7 | sí |
| EDUARDO | 0 | 0 | sí |
| ANDRE | 0 | 0 | sí |
| LAZZARO | 0,0087 | 0,0087 | sí |
**8 / 8 iguales al centavo** (F59, F62 y F65 idénticos).

## Qué cambió en `RONALD\_analisis\llenar_caixa.py`
Respaldo previo a esta tanda: `llenar_caixa.bak_0112d_yanailde.py`. Estado antes de los vouchers: `llenar_caixa.bak_0112c.py`.
**Ojo (honesto):** el código de vouchers lo escribió la ventana agy del encargo `cierre_0112_terminar_cajas.md` a las 22:48, minutos antes de que empezara esta tanda (ese encargo también tenía YANAILDE, punto 2). Esta tanda NO tuvo que editar el programa: lo revisó, lo probó en frío y midió la regresión. Líneas (versión actual):
- 84-86 `es_voucher_bb`: reconoce BANCO DO BRASIL + DEPOSITO/EM DINHEIRO/CEDULAS/NR. DOCUMENTO y sin «Pix».
- 87-93 `_parse_amt_bb`: montos «1.820,00», «2.000,», etc.
- 94-133 `valores_voucher_bb`: OCR RapidOCR con giro 0/90/−90/180, empareja cada NR. DOCUMENTO (13-15 cifras) con el monto que tiene debajo; caché `<foto>#BB` en `_ocr_chat.csv`.
- 242-244: mensaje del cliente con `<Multimedia omitido>` → AVISO POR CONFIRMAR (antes se ignoraba en silencio; no cambia totales).
- 344 y 350-369: si un adjunto no es Pix pero es voucher BB → bloque aparte `(taxa − 0,01, 'voucher BB')` puesto justo después del bloque donde llegó; descarta otra fecha y repetidos por nº de documento; sin monto → POR CONFIRMAR con foto y documento.
- 378-379: AVISO resumen «Vouchers BB en efectivo: N = X R$».

Riesgo conocido: un nº de documento mal leído (WA0953 dio «48287048514383», 14 cifras) no rompe el monto, pero si el OCR no viera el nº de documento, ese voucher no aparecería ni como aviso. Hoy 39/39.

## Skill
`.claude\skills\caixa-diaria\SKILL.md` (respaldo `SKILL.bak_0112_yanailde.md`): signo del voucher corregido a «taxa − 0,01» conservando el texto original, y lección nueva «Vouchers BB en la CAIXA» (frase_control: «VOUCHER BB VA EN BLOQUE APARTE A TAXA MENOS 0,01»).
