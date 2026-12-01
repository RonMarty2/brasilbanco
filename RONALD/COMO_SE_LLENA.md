# Cómo se llenan las planillas de NC Vargas (lo aprendido)
> 30-11-2026. Fuente: 807 Excel ya llenados del WhatsApp de la empresa (`_whatsapp_excel/`, en .gitignore) + los 3 ejemplos que le mandaron a Ronald.
> Método: muestra de 56 planillas leída por un ayudante (Haiku; agy sin cuota) y comprobación por script de Claude. Criterio de Ronald: no revisar día por día, solo muestras y scripts.
> «COMPROBADO» = lo verificó Claude con script. «SUPOSICIÓN» = falta que la empresa lo confirme.

## El negocio
El cliente (en Brasil) deposita **reales** en la cuenta de la empresa y manda el comprobante a su grupo de WhatsApp. La empresa le paga en **bolivianos** a la **taxa** (precio) del día. La taxa cambia cada día (se ha visto de 2,12 a 2,41 Bs por real) y es casi igual para todos los clientes en un mismo día.

## Tipo 1: hoja por cliente y por día (la más común: 514 de 807)
Nombre: `CLIENTE dd.mm.aaaa.xlsx`. Plantilla fija (ej. MARCOS MEZA 27.11).
- **Se llena a mano:**
  - `B4:B11`: las taxas. Cada fila corresponde a una columna: B4 → columna C, B5 → D … B11 → J. Las filas sin uso llevan 1.
  - `C:J` (desde la fila 4): los reales de cada comprobante, en la columna de su taxa.
  - `P4` hacia abajo: cada pago en bolivianos (ENVIADOS).
- **Se calcula sola:** `B15:B22` = taxa × suma de su columna; `A30` = total de bolivianos que se le deben; `N11` = total enviado; `M14` (DIFERENCIA) = enviado − debido.
- **Cerrada** = `M14` ≈ 0. COMPROBADO: cierran 232 de 514 (con diferencia menor a 1 Bs); las demás quedaron con pagos pendientes o de más.
- Colores: cada taxa tiene un color, el mismo que el de su columna de reales (amarillo = C, azul claro = E, verde = F).
- Variante vieja (agosto, 34 hojas): igual, pero dice «cambio» y «BS ENVIADOS».

## Tipo 2: CAIXA (135 de 807; plantilla «CAIXA EM BRANCO 2»)
Lo mismo en portugués y por bloques. Cada bloque tiene su taxa en la fila 1 (A1, G1, M1 …).
- ENVIOU (B, H, N, T, Z, AF, AL) = reales que mandó el cliente. ENVIAMOS (D, J, P, V, AB, AH, AN) = bolivianos que pagamos. COMPROBADO: DANIEL CHAGAS 21.10, D3 = B3 × A1 (5038,48 × 2,34 = 11790,04).
- `F59` SALDO DEVEDOR HOJE = suma de los saldos de los bloques; `F62` SD ONTEM (saldo de ayer) se llena a mano, pero siempre aparece vacío; `F65` = total.

## De dónde salen los reales de cada hoja (COMPROBADO 30-11 con el Drive «Planillas Noviembre»)
- Cada día hay un archivo **«Bass dd-11»** con una pestaña por cuenta que recibe Pix: **nexus, nrk, brito mt / mt brito, bass, arven**. Cada fila es un Pix (pagador, fecha-hora, monto) y la intermediaria descuenta su comisión en la fila de abajo (ej. NEXUS −0,1 %; Arven y Brito cobran tarifa fija de 3,99-9,99 R$).
- Al lado de cada Pix alguien escribe a mano una **etiqueta con el cliente**: «yanailde 28-11», «marcos m», «arthur d 27-11», «helio», «smk 28-11».
  - **La fecha de la etiqueta es la de la hoja del cliente donde entra**, no la del Pix: los 7 Pix de YANAILDE 28.11 llegaron el 26 y 27 y llevan «yanailde 28-11».
  - Sin fecha = entra en la hoja de ese mismo día (MARCOS MEZA 27.11 = Pix etiquetados «marcos m» / «marcos meza» en «bass 27-11»).
  - Los Pix de días anteriores que pasan a un día nuevo se copian en un bloque a la derecha del Bass de ese día (bass 28-11, pestaña nexus, columnas G-L).
- **Cruce por script** (`_analisis/cruce_cliente.py`): YANAILDE 28.11 7/7 montos, MARCOS MEZA 27.11 11/11, STALIN, ADRIANO, LUIZ HENRIQUE y MARCOS VINICIUS 26.11 todos. **21 de 21 reales encontrados.**
  - Sobra un Pix de 150 «marcos m» del 27-11 (dos de 150; la hoja tiene uno): o pasó al día siguiente o quedó sin anotar. Hueco a preguntar.
- Ojo, nombres parecidos: «marcos» (sin m), «marcos m», «marcos d», «marco d / marco dolar» son **clientes distintos**.
- Otras fuentes con la misma etiqueta: **«banco de brasil noviembre»** (extracto del BB; etiqueta en la columna K, ej. «yanilde 1211») y los depósitos en efectivo (Dep dinheiro ATM).
- **«abiertos noviembre»**: Pix sin etiqueta todavía, por cuenta (NRK, NEXUS, BASS…). **«abierto banco de brasil»**: lo mismo del BB.
- Etiquetas que no son clientes (SUPOSICIÓN): «verif» = falta verificar; «usdt» = compra de dólar cripto; «avulso / comp avulso» = suelto, sin cliente fijo; «nc vargas» = la propia empresa; «tarifario-fee» = comisiones.
- Etiquetas más usadas en noviembre (13.223 filas): helio, smk, karina, jairo, arthur d, nc vargas, verif, yanailde, samuel, usdt, marco d, rai, lidiane, rayssa, rei do cambio, marcos m, marciel, orion, sheila, fernanda.

**En una línea:** llenar la hoja de un cliente = filtrar en los Bass (y el BB) los Pix con su etiqueta y la fecha del día, ponerlos en la columna de su taxa, y anotar los pagos en bolivianos.

## Arrastre de saldo
No hay una celda que pase el saldo de un día al siguiente. Lo único visto: YANAILDE 11.09 termina en −98.557,05 y el 12.09 en +98.557,05 (COMPROBADO), así que se compensó al día siguiente, pero a mano (SUPOSICIÓN sobre cómo se hizo).

## Otros archivos (apoyo, no se le piden a Ronald por ahora)
- Extracto Banco do Brasil: depósitos del banco; en la columna G se anota a mano de qué cliente es cada uno (ej. «ARTHUR D 13-08»).
- ABIERTOS: depósitos todavía sin asignar a un cliente; USADOS: los ya asignados (SUPOSICIÓN).
- BASS: Pix recibidos por la intermediaria, con comisión de 0,1 % (SUPOSICIÓN medida en 3 casos).

## Dudas para la empresa (Ronald ya mandó 8 preguntas el 30-11)
- ¿Qué es el −222.555,5 en P4 de YANAILDE 28.11 (un pago negativo)?
- ¿Quién llena SD ONTEM y cuándo?
- ¿Con qué regla se decide a qué cliente pertenece cada depósito del banco?
- ¿Por qué dos taxas distintas en un mismo día y para un mismo cliente (YANAILDE 07.09: 2,37 y 2,385)?

## Registro de lo ya hecho (consultar ANTES de investigar; no repetir)
> Criterio de Ronald 30-11: registrar todo para no volver a aprender ni gastar en lo ya hecho, y poder verificar si hay dudas.

| Fecha | Qué se hizo | Resultado | Cómo verificarlo |
|---|---|---|---|
| 30-11 | Bajar los Excel del WhatsApp de la empresa (celular Xiaomi por USB) | 807 archivos en `_whatsapp_excel/` (no volver a bajar) | carpeta |
| 30-11 | Muestra de 56 planillas leída (Haiku) + comprobación por script | Tipos 1 y 2 descritos arriba; 232/514 hojas cierran | `_analisis/MUESTRA_PLANILLAS.txt` |
| 30-11 | Bajar el Drive «Planillas Noviembre» | Bass por día, BB, abiertos en `_drive_noviembre/` | carpeta |
| 30-11 | Etiquetas del Drive | 13.223 filas (con ruido) | `_analisis/etiquetas_drive.py` → `etiquetas_noviembre.csv` |
| 30-11 | Cruce hoja ↔ Drive en 6 hojas | 21/21 reales encontrados; sobra un 150 de «marcos m» 27-11 | `_analisis/cruce_cliente.py "<regex>" <hoja>` |
| 30-11 | Llenar hoja a ciegas desde el Drive | MARCOS MEZA 27.11: 11/11 + el 150 sobrante. YANAILDE 28.11: 7/7 IGUAL (42.805 R$), tras corregir: un Pix copiado al Bass del día siguiente se cuenta una sola vez (máximo por archivo, no suma) | `_analisis/llenar_cliente.py "<CLIENTE>" dd.mm.aaaa "<regex>" --comparar <hoja real>` → `_pruebas/` |
| 30-11 | Abrir chats por adb en el Xiaomi | NO se puede: falta «Depuración USB (ajustes de seguridad)»; leer pantalla sí. No reintentar | — |
| 30-11 | WhatsApp de la empresa vinculado a WhatsApp Web (Chrome de la PC) | Funciona; ojo: abrir un chat lo marca como leído en el celular de la empresa | web.whatsapp.com |
| 30-11 | Leer por WhatsApp Web el grupo «Yanailde Rojas- NC Vargas» y «MARCOS MEZA - NC VARGAS» (quedaron como LEÍDOS en el celular) | **La TAXA sale del chat:** «PAGAMENTOS 🚀» escribe solo el número (28-11: 2,125 a las 11:51; 2,115 a las 14:59; 2,11 a las 17:33). La hoja YANAILDE 28.11 usa 2,125 = la primera del día → varias taxas en un día = cambió durante el día (explica B4..B11). El cliente reenvía fotos/PDF de comprobantes; «13600» suelto = monto. **Hueco:** la web solo trajo desde el 28-11 (nada del 26-27 aunque hay Pix con su etiqueta) y MARCOS MEZA termina el 10-09: el historial viejo de la web está incompleto (lo que Ronald sospechaba); lo nuevo sí llega | `_chats/YANAILDE.txt`, `_chats/MARCOS_MEZA.txt` |
| 30-11 | Crear el ayudante `llenador-planilla-cliente` (`.claude/skills/llenador-planilla-cliente/SKILL.md`) | Pasos: etiqueta → llenar_cliente.py → taxa de PAGAMENTOS (primera del día; POR CONFIRMAR si cambia) → pagos en Bs = HUECO → comparar | abrir el SKILL.md |
| 30-11 | Ver en WhatsApp Web las fotos del 30-11 del grupo Yanailde (ayudante Haiku, solo lectura; 8 fotos) | **Fuente de los pagos en Bs (columna P) HALLADA:** el cliente escribe el monto («13600», «20.000») y reenvía el QR de la cuenta boliviana a pagar (Banco Ganadero, Banco FIE…; QR sin monto); PAGAMENTOS paga con QR Simple desde UniMóvil Plus (Banco Unión) y responde citando ese QR con el comprobante (Bs 13.600,00 a las 11:03; Bs 20.000,00 a las 12:59). Los montos coinciden con lo que escribió el cliente. El cliente también reenvía los comprobantes Pix en R$ (a Brito Intermediação, 28-11) y PDF (sicredi, comprovante). Visto «❌2,135❌» y «❌2,13❌» (SUPOSICIÓN: así se marca la taxa; falta confirmar quién y qué significa la ❌) | WhatsApp Web, grupo Yanailde, 30-11 |
| 30-11 | Leer por WhatsApp Web el grupo «KARINA - NC VARGAS» (Ronald eligió B; quedó LEÍDO en el celular) para aprender la CAIXA | **La CAIXA ya no se manda al grupo desde octubre:** el último Excel del grupo es «KARINA 121026.xlsx» (búsqueda del grupo; en lo bajado del celular el último es KARINA 211026) → no hay CAIXA de noviembre en el chat. La web trae del 23-10 al 30-10 y hoy 30-11; **01-11 a 29-11 no carga** (ni con «obtener mensajes anteriores»). Proceso visto: PAGAMENTOS 🚀 saluda («Bom dia amigos e clientes!») y publica la taxa con coma (28-10: 2,23 → 2,24 → 2,245; 29-10: 2,25); la vista previa la muestra entre ❌ («❌2,13❌», «❌2,24❌»); cierra el día a las ~20:30 con «estamos encerrando nossas operações por hoje». 30-11: pagos QR «Procesado» en Bs y un «Pix enviado» de R$ 14.400 reenviado. Sin stickers en lo cargado. NO se guardó KARINA.txt (284 de 370 mensajes salían sin fecha) | WhatsApp Web, grupo KARINA |
| 30-11 | Buscar en el Drive compartido una carpeta de octubre (ayudante Haiku, solo lectura) + contar tipos por mes (script) | NO hay «Planillas Octubre»: solo «Planillas Noviembre» (dueños papu18992 y 201805537). CAIXA por mes en lo bajado: ago 30, sep 41, oct 63 (oct = la mitad de las hojas) → sigue en uso; no hay CAIXA de noviembre ni Bass de octubre → **la CAIXA no se puede probar** hasta tener una de las dos | Drive «Compartido conmigo» |

**Huecos:** taxa → RESUELTO (mensaje de PAGAMENTOS en el grupo del cliente; falta confirmar qué taxa va a cada Pix cuando cambia en el día). Pagos en Bs (columna P) → FUENTE HALLADA 30-11: comprobantes QR Simple (Banco Unión) que PAGAMENTOS publica en el grupo del cliente, citando el QR que mandó el cliente; leerlos es por imagen (falta automatizar).
| 30-11 | Aprender la CAIXA con los mensajes: cruzar «HELIO 27.10.2026» (única CAIXA del 22-30/10) con el grupo HELIO en WhatsApp Web (ayudante Haiku, solo lectura) | En la hoja: ENVIAMOS = ENVIOU × 2,24 aunque A1 = 2,25 (la diferencia es el saldo B49); J18 = 2900 redondo (el cliente pidió Bs); F62 SD ONTEM = 1265,79 SÍ lleno aquí. **El grupo HELIO en la web solo trae desde 30-11 17:40**; «obtener mensajes anteriores» no carga octubre → hace falta exportar el chat desde el celular | WhatsApp Web, grupo HELIO |
| 30-11 | Sacar comprobantes de octubre del celular por cable (adb pull, solo copiar; Xiaomi 2201116TG = LNSWTCOZV8CABUSG; también hay un HUAWEI conectado) | Copiar archivos SÍ funciona (tocar la pantalla no). WhatsApp Images del Xiaomi: 4224 fotos de octubre, 82 del 27-10 → `RONALD/_whatsapp_img/2026-10-27/` (en .gitignore). Las fotos no dicen de qué grupo son: se cruzan por monto con la CAIXA | `adb -s LNSWTCOZV8CABUSG pull` |
| 30-11 | Leer las 82 fotos del 27-10 (Haiku → `_whatsapp_img/2026-10-27/_leido.csv`) y cruzarlas con CAIXA HELIO 27.10 por monto | 23 Pix R$ (60.261, a NRK/Brito/nexus «BASS PAGO»), 53 QR Bolivia (40 pagados por BUSTAMANTE MONTAÑO ANA ELVIRA, Banco Económico; 4 repetidos), 2 USDT, 1 efectivo. **Con HELIO casi no cruza**: de 47 ENVIOU solo 6 montos redondos coinciden (pueden ser casualidad) y NINGÚN ENVIAMOS sale en un QR → los ENVIAMOS de la CAIXA son cálculos (ENVIOU × taxa), no pagos sueltos; los comprobantes de Helio no están entre las fotos bajadas. **Las fotos solas no alcanzan: hace falta el texto del chat** (exportar) | `_leido.csv` |
| 30-11 | Exportar por cable el TEXTO de 8 chats (HELIO 16 973 líneas, KARINA 14 283, LIDIANE 3 969, YANAILDE 2 876, MARCOS MEZA 2 338, FERNANDA MARIA 1 253, DANIEL CHAGAS 1 206, JOSÉ ALBERTO 661), del 16-08 al 30-11 | Hecho: `RONALD/_chats/*.txt` (zips en `_chats/_zip`). Cómo: «Depuración USB (ajustes de seguridad)» activada; WhatsApp ⋮ → Más → Exportar chat → Sin archivos → Drive (cuenta constructoracp2) → Descargar en el teléfono → adb pull; luego se borró de Drive + papelera y de Download. La hoja de compartir NO guarda local (WPS pide cuenta). Script: `ui.py`/`exp.py` (uiautomator + input tap). |

## CAIXA aprendida con el chat (30-11, cruce de HELIO 27.10 con el chat exportado) — COMPROBADO por script
Cómo se escribe el día en el grupo del cliente:
1. **Pedido:** el cliente (o su encargado, ej. «atendimento Brito» en el grupo de Helio) manda 2 fotos (comprobante Pix en R$ + QR boliviano) y escribe **solo el monto en bolivianos** («1001.28»). Ese número es el **ENVIAMOS** de la fila.
2. **Pago:** PAGAMENTOS 🚀 responde con 2 fotos (el comprobante del QR pagado). Sin texto.
3. **ENVIOU** (reales) = ENVIAMOS ÷ precio del cliente. El cliente a veces lo escribe: «50,00x2,23=111,5».
4. **Bloques = cambios de taxa:** cada «❌2,24❌» de PAGAMENTOS abre un bloque nuevo (A1, G1, M1…); los pedidos que siguen van a ese bloque, en el orden del chat.
5. **Cierre:** «⚠️estamos encerrando nossas operações por hoje⚠️» (~20:30). Esa noche el cliente escribe «Saldo 1.580,08» = **F65 SALDO DEVEDOR TOTAL** del día.
6. **SD ONTEM (F62) = el «Saldo» de la noche anterior** (= F65 de la CAIXA anterior). Cadena comprobada en 14 hojas de Helio (ago-oct); ej. 10.09 = «6337,13-371,14=5.965,99».
- Prueba 27-10: bloque 2,25 → 10/10 ENVIAMOS del chat, mismo orden; bloque 2,245 → 12/12. Bloque 2,24 → solo 6 de 25 en el chat del 27 (4 más aparecen el 28-10): ese bloque junta pedidos de otro día o de otro grupo (HUECO).
- **Precio del cliente ≠ taxa publicada (SUPOSICIÓN):** Helio paga 0,01-0,02 menos (taxa 2,25 → 2,24; 2,245 → 2,23; 26-10: taxa 2,18 → «x2,16»). Por eso ENVIAMOS = ENVIOU × 2,24 con A1 = 2,25 y la diferencia queda como SALDO (B49/B50). Falta confirmar la regla con la empresa.

## Emojis y palabras del chat (8 chats, 16-08 a 30-11, 48 mil mensajes; conteo por script)
| Qué se ve | Quién | Qué significa para la planilla |
|---|---|---|
| «Bom dia amigos e clientes! 🫱🏻‍🫲🏼🚀» | PAGAMENTOS | Abre el día (sin dato) |
| «❌2,24❌» (1 025 veces) | PAGAMENTOS | **Taxa nueva** desde esa hora → bloque nuevo / B4..B11 |
| número solo («1001.28», «20.000») | cliente | Monto en **Bs** a pagar (ENVIAMOS / columna P) |
| «50,00x2,23=111,5» (420) | cliente | Reales × su precio = Bs |
| 2 fotos de PAGAMENTOS tras un pedido | PAGAMENTOS | Pago hecho (QR pagado) |
| «Qr vencido» | PAGAMENTOS | No se pagó: el cliente manda QR nuevo (no es fila nueva) |
| «Doble» (Romer/Nicol Conferencia) | control | Comprobante **repetido**: no se suma |
| «No es nuestro» | control | El Pix no llegó a cuentas de la empresa: **no se suma** |
| «Caiu» | control/cliente | El Pix llegó (ya se puede pagar) |
| «Sumo» + número «En bs» | PAGAMENTOS | Suma de varios comprobantes → un total en Bs |
| «Do saldo» / «Saldo» tras un monto | cliente | Pagar con el saldo a favor, no con un Pix nuevo |
| «Saldo 1.580,08» de noche | cliente | Saldo del día (F65); mañana es SD ONTEM |
| ✅ de noche, tras el Excel | cliente | Aceptó la planilla del día |
| «⚠️ nao garantimos cotação⚠️» | PAGAMENTOS | Aviso: la taxa puede cambiar |
| «⚠️estamos encerrando…⚠️» | PAGAMENTOS | Cierre del día |
| 🚨 / 🟢 «Sistema Restabelecido» | empresa | Banco caído / vuelve (sin dato) |
| «Se eliminó este mensaje» (480), «Esperando este mensaje» (795) | — | No se puede leer: **hueco** si era un monto |
| 👁️, 🙏, 😂 | cliente | Apuro o charla (sin dato) |

| 30-11 | Cruzar chat HELIO (texto exportado) con CAIXA HELIO 27.10 y 21.10; catalogar emojis de los 8 chats (script) | Secciones «CAIXA aprendida con el chat» y «Emojis y palabras» de arriba; ayudante `.claude/skills/caixa-diaria/SKILL.md` | `grep "^27/10/2026" _chats/"HELIO - NC VARGAS.txt"` |

| 30-11 | Prueba a ciegas CAIXA HELIO 21.10 con caixa-diaria | 65/66 ENVIAMOS; reglas nuevas en la skill (mismo precio = mismo bloque, bloque aparte tras cierre, «Preciso de N», precio fijo 2,33, F65 = saldo de la noche) | `python RONALD/_analisis/caixa_a_ciegas.py "HELIO - NC VARGAS.txt" 21/10/2026 20/10/2026` |
| 30-11 | Armador de CAIXA en Excel desde el chat | HELIO 21.10: 66/66 pedidos y taxas; total difiere (ENVIOU real = Pix de fotos). HELIO 20.10: chat sin la mañana (faltan 17-19/10). Daniel: montos solo en fotos | `python RONALD/_analisis/llenar_caixa.py "HELIO - NC VARGAS.txt" 21/10/2026 --real "HELIO 21.10.2026.xlsx"` |

- 30-11 22:55 · Chat HELIO con multimedia ya en C:\Users\lmigurasil_fotos_local\zip_helio (nombres de foto = los del celular, se cruzan con pix_21-10.csv; el 21/10 también manda adjuntos «atendimento Brito»). Sigue: ENVIOU por bloque = suma de Pix de Helio del bloque → ver si F65 = 662,56. Relevo: _AGENTES_CENTRAL
elevos
etomar_caixa_helio_3011.md
- 30-11 22:55 · Chat HELIO con multimedia ya en C:/Users/lmigu/brasil_fotos_local/zip_helio (nombres de foto = los del celular, se cruzan con pix_21-10.csv; el 21/10 también manda adjuntos «atendimento Brito»). Sigue: ENVIOU por bloque = suma de Pix de Helio del bloque → ver si F65 = 662,56. Relevo: _AGENTES_CENTRAL/relevos/retomar_caixa_helio_3011.md
