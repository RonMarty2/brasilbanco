---
name: caixa-diaria
description: "Llena la CAIXA (planilla en portugués por bloques de taxa: ENVIOU / ENVIAMOS / SALDO) de UN cliente de NC Vargas para UN día, leyendo el chat exportado de su grupo de WhatsApp. Usar al pedir «llena la CAIXA de <cliente> del <día>» o con clientes que trabajan con CAIXA (Helio, Karina, Daniel Chagas…)."
argument-hint: "<CLIENTE> <dd.mm.aaaa>"
---
# caixa-diaria (brasilbanco · NC Vargas)
Creado 30-11-2026. Ronald: «debes aprender con los mensajes del WhatsApp»; «necesitas entender los emojis y mensajes, no solo montos».
La hoja tipo 1 (REALES / taxa / ENVIADOS) es de `llenador-planilla-cliente`, no de este ayudante.

## Antes de nada
1. Lee en `RONALD/COMO_SE_LLENA.md` las secciones «Tipo 2: CAIXA», «CAIXA aprendida con el chat» y «Emojis y palabras». No re-investigar lo que está en su «Registro de lo ya hecho».
2. Fuente: `RONALD/_chats/<GRUPO> - NC VARGAS.txt` (exportado del celular, 16-08 a 30-11). Para días nuevos hay que volver a exportar (receta en el registro, fila «Exportar por cable»). Solo LEER WhatsApp; nunca escribir.
3. Plantilla vacía: `RONALD/CAIXA EM BRANCO 2.xlsx`. Datos de clientes no van a git.

## Pasos (por script; el chat de un día son ~100-350 líneas)
1. `grep "^d/m/aaaa"` (sin ceros a la izquierda: `27/10/2026`) en el chat del cliente.
2. **Bloques:** cada taxa DISTINTA del día = un bloque (A1, G1, M1…), en el orden en que aparece; si una taxa vuelve, sus pedidos se suman a su bloque. Lo de después de «encerrando» va a un bloque aparte. Si el día arranca sin «❌», la taxa es la última del día anterior.
3. **Filas:** cada número solo del cliente (o su encargado) = ENVIAMOS en Bs, en el bloque de la taxa vigente a esa hora, en el orden del chat. Saltar los que el control marcó «Doble» o «No es nuestro», y los «Qr vencido» que se repiten con QR nuevo.
4. **ENVIOU** = ENVIAMOS ÷ precio del cliente. Si el cliente escribió «a x p = b», usar ese p. Si no, el precio es menor que la taxa (Helio: 0,01-0,02 menos; SUPOSICIÓN): marcarlo como POR CONFIRMAR, no inventarlo.
5. **«Do saldo» / «Sumo»**: no son Pix nuevos; anotarlos aparte como pago con saldo.
6. **F62 SD ONTEM** = el «Saldo …» que el cliente escribió la noche anterior. Al final comparar F65 con el «Saldo» de esa noche.
7. **Comparar** con la CAIXA real si existe (`_whatsapp_excel/<CLIENTE> dd.mm.aaaa.xlsx`): cuántos ENVIAMOS coinciden por bloque y diferencia de F65. Informar a Ronald en simple: cuántos de cuántos y qué faltó.

## Prueba a ciegas HELIO 21.10 (30-11, script `RONALD/_analisis/caixa_a_ciegas.py`)
Resultado: 65 de 66 ENVIAMOS acertados; el que faltó era «Preciso de 100» (pedido en palabras). Correcciones que salieron:
- **Mismo precio = mismo bloque:** todos los ratos con taxa 2,34 van juntos en A1 (42 filas), aunque en medio hubo 2,345 y 2,335. Bloque = taxa distinta, no cada «❌».
- **Pedidos después de «⚠️encerrando⚠️»** van a un bloque aparte al final (S1), aunque la taxa sea la misma.
- **«Preciso de N» / «paga ese pra mim»** = pedido de N Bs: contarlo.
- **Precio de Helio POR BLOQUE = taxa sin el medio centavo − 0,01** (30-11, HELIO 21.10: 2,345 y 2,34 → 2,33; 2,335 → **2,32**, los 15 del bloque cuadran; 27-10: 2,25→2,24, 2,245→2,23). ENVIOU = ENVIAMOS ÷ precio del bloque. Antes se suponía 2,33 fijo todo el día y era falso (F65 471,78 → 606,44 con la regla; real 662,56). La columna ENVIOU no va en el mismo orden que ENVIAMOS, y trae además Pix sueltos sin pedido (21.10: 150, 15, 65, 350 R$) que solo están en las fotos.
- **SALDO de cada bloque** = ΣENVIOU × taxa − ΣENVIAMOS; F59 = suma de saldos; F65 = F59 + F62, y debe dar lo que el cliente escribe esa noche («662,56 devemos» = F65 exacto).
- La taxa del arranque NO es siempre la última de ayer (20-10 cerró 2,33; la hoja del 21 arrancó en 2,34): si el día empieza sin «❌», marcarla POR CONFIRMAR.

## Armador (30-11): `python RONALD/_analisis/llenar_caixa.py "<chat>.txt" dd/mm/aaaa --real "<CAIXA real>.xlsx"`
Copia la plantilla vacía, pone taxas, ENVIAMOS por bloque, ENVIOU = ENVIAMOS ÷ precio del cliente y F62; deja AVISOS de lo que no sabe; con `--real` compara.
- HELIO 21.10: 66/66 pedidos y las 4 taxas exactas. F65 sale 471,78 contra 662,56 real: los ENVIOU reales son los Pix de las fotos (2 de 43 no son ENVIAMOS ÷ 2,33) → para el total exacto hacen falta las fotos del día.
- Taxa al arrancar sin «❌»: se usa precio del cliente + 0,01 (acertó el 21-10 y el 20-10; POR CONFIRMAR).
- HELIO 20.10: 41/91, sin ninguno equivocado: el chat del celular NO tiene 17, 18, 19 ni la mañana del 20-10 (ni 3-6/10). Antes de llenar, mirar que el chat tenga el día entero.
- DANIEL CHAGAS escribe los montos solo en fotos/PDF: con el texto no se puede; hace falta leer las fotos.

## Con el chat CON multimedia: total EXACTO (01-12, HELIO 21.10: F65 662,56 = real)
`python RONALD/_analisis/llenar_caixa.py "<chat>.txt" dd/mm/aaaa --chatpix "<zip exportado con multimedia>" [--real ...]`
- ENVIOU de cada bloque = la lista de TODOS los comprobantes Pix adjuntos mientras rige esa taxa, de «Helio:» y de «atendimento Brito» (su encargado; manda la mayoría). No se empareja foto con pedido: basta la suma por bloque.
- Los adjuntos que son QR bolivianos (Bs 0.00, «Vence el…») NO son Pix: se descartan solos (el texto no tiene «Pix» ni «R$»).
- La hora del comprobante es de Brasil (1 h más que la del chat, Bolivia).
- PDF que es solo imagen → se dibuja y se lee con OCR. Foto con monto sin centavos («R$2000») → se relee al doble (era «R$ 20,00»). El texto leído queda en `_ocr_chat.csv` junto al zip: la 2.ª vez tarda segundos.
- Si queda un «Pix sin monto legible», mirar esa foto a mano antes de dar el total.
- **Lectura de Pix (01-12, HELIO 02/03/11/12.09, medido):** el OCR escribe «R$» como «RS»/«Rs», lo pega («R$2.000,00»), lo pierde («Valor R 250,00», picpay) o es Wise («2.329 BRL»); un SICOOB «Ver comprovante» no dice «Pix». Todo eso ya lo lee `valor_pix`. Con eso los Pix del chat = los ENVIOU reales: 21.10 68/68, 12.09 72/72, 11.09 y 03.09 con 1 distinto.
- **Pix repetido (01-12):** el mismo comprobante llega dos veces (dos capturas, o la misma foto reenviada horas después). Se cuenta una vez si coincide el ID del Banco Central COMPLETO («E» + 31 caracteres seguidos) o el mismo monto con la misma hora al segundo. NO usar un ID cortado: los Nubank comparten el comienzo «E18236120…» y se borraban Pix buenos (21.10 cayó de exacto a −18.890). Comprobante con fecha que no es hoy ni ayer (C6BANK del 14/08 en el 02.09) no se cuenta.
- **Lo de antes del 1.er ❌ va en su propio bloque (01-12, HELIO 03.09):** si el día cierra con un ❌ igual a la taxa de ayer (2,39), la mañana se mezclaba con él y quedaba con taxa de ayer.
- **Pedido con letras: «1000bs» (01-12, HELIO 12.09)** es un pedido; con eso 12.09 queda EXACTO (3977,58).
- **Lo que el chat no tiene (01-12):** la CAIXA real a veces trae pedidos que no están escritos en el chat (11.09: 160 y 500 Bs, y 1949,1 dos veces), junta dos pedidos en uno (12.09: 3504 + 109,5 = 3613,5) o no cuenta un pedido que el atendimento volvió a escribir horas después (03.09: 11950 y 597,5 a las 10:54/12:08 y otra vez a las 18:29). Eso lo decide el operador: el armador lo deja como POR CONFIRMAR, no lo adivina.
- **Días que no se pueden armar desde el chat:** los que tienen fotos «omitidas» en la exportación (01.10, 07.09, 08.09, 10.09, 10.10, 19.08, 20.10, 27.10, 28.08, 30.09: 66 a 360 omitidas). Hay que exportar de nuevo esos días con multimedia o sacar los comprobantes del banco.

## Huecos conocidos (decirlos, no taparlos)
- Hay bloques con pedidos que no están en el chat de ese día (HELIO 27.10, bloque 2,24: 6 de 25) → vienen de otro día u otro grupo. Buscar en el día siguiente antes de declararlo faltante.
- «Se eliminó este mensaje» / «Esperando este mensaje»: monto ilegible → hueco.
- La regla exacta del precio del cliente frente a la taxa no está confirmada por la empresa.
- **Precio de la mañana (01-12, COMPROBADO 14 de 14 saludos) y pie de foto de QR:** la tasa inicial está en la 2.ª línea del saludo «Bom dia» de PAGAMENTOS (`❌2,405❌`) antes del primer pedido; **`llenar_caixa.py` ya la lee** (`--taxa-ini` > saludo «Bom dia» > regla anterior `POR CONFIRMAR`) y también lee el **pie de foto (líneas 2+ tras `(archivo adjunto)`) solo en adjuntos NO-Pix** (`valor_pix(fn) is None`, evitando falsos positivos en Pix que traen su monto en R$ como pie). En 18 cajas de Helio (sin `--taxa-ini`, con `--sd-ontem real`): **`03.09` queda 100 % EXACTO al centavo** (`2.948,91 = 2.948,91`, `95/95` pedidos, `93/93` Pix, igual que `21.10` y `12.09`), y `31.08` recupera 4 pedidos (`4410`×2, `25`, `100`, dif `+8.706 → -239`). `comparar.py` mantiene `--taxa-ini real` y muestra alerta amarilla si `taxa_manana ≠ A1`.
- **Filas (01-12):** al leer una CAIXA hecha a mano, cada columna llega hasta su fórmula `=SUM(...)`, a veces más abajo de la fila 45 (HELIO 01-03.09, 19.08, 21.08, 30.09).

- **Fotos del celular FUERA de SynologyDrive (30-11, Ronald: «mi pc está super lenta»):** 751 fotos (99 MB) + OCR en la carpeta sincronizada pusieron a Synology Drive en ~3 núcleos. Se bajan y se leen en `C:\Users\lmigurasil_fotos_local\<fecha>`; al repo solo va el CSV leído. El OCR local (`_analisis/ocr_fotos.py`) va en UNA sola parte y solo sin Dota.
- **ENVIOU desde las fotos Pix (30-11, HELIO 21.10, comprobado):** `llenar_caixa.py ... --pix pix_<dia>.csv` (CSV de `pix_de_ocr.py` sobre el OCR). Si ENVIAMOS ÷ precio no da redondo y hay un Pix del día a ±0,5 %, va el Pix (2000 por 2008,62; 4095 por 4103,82; 603,44): con eso el bloque 2,335 queda IGUAL al real. Lo que falta para F65 exacto (565,70 → 662,56 = 96,86) son 3 pedidos donde el cliente mandó un Pix DISTINTO de lo pedido: 260 Bs ↔ Pix 150 (no 111,59); 174,75 Bs ↔ Pix 15 + 65 (no 75); 820,16 Bs ↔ Pix 350 (no 352). Eso solo se resuelve emparejando cada foto Pix con su pedido por la hora (la hora del comprobante cae justo antes del número en el chat). PENDIENTE.
- **ENVIOU NO va pegado a cada pedido (30-11, HELIO 21.10, medido):** en la CAIXA real la columna ENVIOU es la LISTA de Pix que mandó el cliente en ese bloque, y ENVIAMOS es la lista de pagos en Bs: casi siempre van de a pares, pero hay Pix sueltos (15 y 65) y pedidos sin su Pix (260 Bs). El saldo solo depende de las sumas por bloque.
- **Emparejar foto con pedido por la hora NO sirve (30-11, probado):** con ventanas de 3, 5 y 10 min acierta 19, 23 y 34 de 68, y sobran 17-28 de otros clientes. Causas: (1) las fotos exportadas sueltas no dicen de qué grupo son; (2) 119 de 251 comprobantes no tienen la hora legible; (3) 10 de los 68 Pix de Helio no están entre las fotos (¿PDF o mal leídos?); (4) los Pix sueltos llegan hasta 1 h después del pedido (260 Bs a las 11:25, Pix 150 a las 12:27). El pagador del Pix es el cliente final de Helio, no Helio: tampoco sirve para separar.
- **Para el total exacto, exportar el chat CON multimedia** (cada foto queda nombrada en el chat, dentro del grupo correcto). Sin eso, el armador deja los Pix sueltos como POR CONFIRMAR.

- 01-12 (KARINA, 2.º cliente): el MISMO programa sirve para otros clientes. Karina escribe pedidos con punto de miles («7.630», «33.000») -> se leían 7,63; arreglado (`numbs`, solo pedidos en Bs). Con eso, 7 días de Karina: 463 de 474 pedidos iguales a la real (98 %). Su chat NO trae fotos de Pix -> sin el chat exportado CON fotos no sale el saldo final. Para cualquier cliente: pedir su chat «con archivos».

- 01-12 · DECISIÓN DE RONALD (A): desde HOY cierra las cajas A MANO como siempre (jefe: empieza cuando «Gamora»/José avisa «estamos cesando nuestras operaciones», ~20:30; 1-1,5 h; manda al grupo; datos exactos o se paga de más/de menos). El programa corre DESPUÉS sobre los mismos chats y solo COMPARA; no reemplaza su caja hasta que salga igual varios días. Transcripción del jefe: `RONALD\WhatsApp Ptt 2026-12-01 at 07.29.54_TRANSCRIPCION.txt`.

- 01-12 (HELIO 31.08): PDF del Banco do Brasil trae «R$ 200,0031/08/2026» (monto pegado a la fecha) -> se buscaba primero el monto con centavos; ahora salen 200 y 1942,75 = ENVIOU real. Lo que falta del 31.08 son pedidos que NO están en el chat (4410 x2, 25, 100 x2) y un 681 que el chat repite 4 veces («Ese me rechazo»): los pone/quita el operador -> POR CONFIRMAR, no adivinar.
- 01-12 · Ronald: «tenemos que hacer un SaaS para el negocio de principio a fin». El programa de la caja es el MOTOR de ese SaaS; no se arma el SaaS sobre un motor que aún no cuadra varios días seguidos.

## Lección 01-12 · lo que contó Ronald (de la empresa; POR COMPROBAR con datos)
- **PRUEBA DE FUEGO (Ronald, 01-12):** «no debes mandar nada a ningún lado todavía; la persona que hace hará, pero nosotros también haremos y luego verificaremos si sacamos igual que Sibie». La CAIXA que armamos NO se envía a ningún grupo: se compara al centavo con la que manda Sibie (el que cierra hoy) y se anota cada diferencia y su causa.
- **Voucher impreso del Banco do Brasil:** al tipo de cambio definido se le SUMA 0,01 (comisión de ese voucher). Puede valer solo para ese tipo de depósito, no para todo el banco: no generalizar. Explicaría casos «precio del cliente + 0,01» ya vistos. Comprobarlo en cajas pasadas antes de volverlo regla.
- **Marcas de Conferencia (Romer y Nicol) en las listas:** «x» = extracto/voucher/foto que NO entró (no llegó a la cuenta); «2» = DUPLICADO (ya lo mandaron antes). Ninguno de los dos se suma; se lee la marca antes de contar el pago.
- **Chats del cierre: desde el CELULAR, no del navegador (01-12, Ronald: «¿por qué cerraste mi navegador? ¿no se supone que estás usando desde mi celular?»):** los chats de la noche se exportan del celular («Exportar chat → Incluir archivos», por adb) a `C:\Users\lmigu\brasil_fotos_local\cierre_<dd-mm>\<GRUPO>\{chat,nuestra,sibie}`. El Chrome de Ronald (WhatsApp Web) NO se abre, cierra ni maneja para esto. Si su navegador se cierra mientras trabajamos, se busca con evidencia (hora de inicio de chrome.exe, conversaciones agy) antes de responder.
