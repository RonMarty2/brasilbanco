# El negocio explicado (para alguien que empieza hoy)
> 01-12-2026 (noche). Se actualiza cada vez que aprendemos algo. Lo que sigue sin confirmarse dice **(por confirmar)**.

## 0. Lo que ya sabemos (al 01-12 noche)
Ya comprobamos con datos reales **12 de los 13 puntos** del negocio:
- **Pagos en bolivianos:** **67 de 67 (100 %)** en 5 hojas de 4 clientes (Karina, Fernanda, Lidiane y Yanailde) salen uno a uno de las fotos de comprobantes QR que manda **PAGAMENTOS 🚀** (el Banco Económico llega en **2** fotos repetidas y manda la fecha impresa en el comprobante).
- **De qué cliente es cada Pix:** cada cliente tiene su propio grupo de WhatsApp; juntando las fotos del grupo con quién pagó antes, se acierta **322 de 342 (94,2 %**, con **97,3 %** de precisión) en días con chat completo, y **4.643 de 8.136 (57,1 %)** solo con meses anteriores sin ver chats.
- **Hoja por cliente:** ya salen **109 de 110 (99,1 %)** montos en reales (**13 de 18** hojas iguales; **0 de 5** diferencias son errores del programa), **88 de 88 (100 %)** precios por columna y **Yanailde 28.11** completa exacta al centavo; falta solo leer las fotos QR cuando el cliente no escribe el monto.
- **CAIXA en otros clientes y quién usa cada formato:** Karina (**36 de 36** pagos), Lidiane (**13 de 13**, saldos exactos al centavo) y Fernanda (**14 de 14**) siguen la misma lógica que Helio; en **101** Excel revisados, Karito cierra siempre en CAIXA (**41 de 41 = 100 %**), mientras Helio y Carlos usan la hoja en español en clientes clásicos (**37 de 48**).
- **Saldo de la noche y ✅:** los escribe la **empresa**, no el cliente (**140 de 191 = 73,3 %** la empresa y **39 de 191** Helio en su propio grupo; los clientes solo **12 de 191 = 6,3 %**, y **0 de 155** de noche; el ✅ lo pone la empresa **184 de 210 = 87,6 %**). En CAIXA, el saldo de ayer coincide con el cierre anterior **8 de 8** días seguidos.
- **Pedidos que parecían faltar del chat:** en **6** días completos de Helio, **10 de 13** sí estaban en el propio chat (**5** al pie de la foto del QR, **2** dentro de la imagen QR, **2** correcciones o sumas y **1** ajuste de error); **2 de 13** eran mensajes eliminados y solo **1 de 13** quedó sin rastro.
- **Pagos «abiertos» y «verif»:** «abierto» es un Pix sin cobrar que pasa al día siguiente a la primera cotización; en meses anteriores, **213 de 815 (26,1 %)** pasaron a un cliente en una mediana de **2 días** y **227 de 815 (27,9 %)** a «verif» o uso interno (**440 de 815 = 54,0 %** explicados). «verif» son revisiones por lotes (**366** en Bass y **66** en Banco do Brasil en noviembre, **0** pasaron a cliente).
- **Extracto del Banco do Brasil:** el **96,9 % (835 de 862** en noviembre) son depósitos en efectivo en cajero en la cuenta de la empresa; se etiquetan a la derecha (**800 de 862 = 92,8 %**) y entran a las mismas columnas de reales que los Pix (**12 de 12 = 100 %** en Samuel).
- **Variante vieja «cambio»:** ya está en desuso (**34 de 811** archivos, **0** en noviembre) y hacía exactamente las mismas cuentas que la hoja estándar.
- **Quién es quién:** José es **Gamora** y maneja **PAGAMENTOS 🚀** (**269 de 275** cierres); **Carlos Vargas** es el jefe/encargado operativo (autor en **548 de 807** Excel); **Helio** es «sibie» (**586** Excel editados); y el número `+591 67281404` es **Karito** (**43 de 43** mensajes en español y siempre cierra en CAIXA).
- **Precio del cliente vs. precio publicado:** en el Excel no hay descuento especial; **PAGAMENTOS 🚀** publica el mismo precio en los **8** grupos (**38 de 38** mañanas) y el Excel usa ese precio exacto (**71 de 76 = 93,4 %** en Helio y **826 de 935 = 88,3 %** en otros **49** clientes). Helio solo cotiza **0,01** o **0,015** menos a su propio cliente final en el chat (**192 de 207 = 92,8 %**) y la diferencia queda a su favor en el saldo.
- **Varios precios en un día:** a cada Pix le toca el último aviso «❌precio❌» según la **hora en que el mensaje llegó al chat** (**496 de 500 = 99,2 %** en **6** días completos; cuando choca con la hora del comprobante, gana la hora del chat **20 de 21 = 95,2 %**).

## 1. El negocio en 3 frases
- Personas y comercios **en Brasil** necesitan pagar cosas **en Bolivia**. Le mandan **reales** (la moneda de Brasil) a NC Vargas desde su banco, con una transferencia instantánea llamada **Pix**.
- NC Vargas paga por ellos **en bolivianos**, en Bolivia, escaneando el código QR de la cuenta boliviana que el cliente le pasa.
- La empresa gana con el **precio del real** (la «taxa»): compra los reales un poco más barato de lo que los vende. Ejemplo: si hoy el real «vale» 2,24 Bs, por R$ 1.000 el cliente recibe 2.240 Bs.

## 2. Un día real, paso a paso
Cada cliente tiene **su propio grupo de WhatsApp** con la empresa (hay unos 70; lo confirmó la empresa el 01-12). Todo el día pasa por esos grupos.

| Hora | Qué pasa | Quién | Qué se anota | ¿Te toca? |
|---|---|---|---|---|
| Mañana | Saludo «Bom dia amigos e clientes!» y, en la línea de abajo del mismo mensaje, el **precio con el que arranca el día** (ej. 2,24). Si el precio cambia más tarde, sale escrito así: «❌2,25❌» | La cuenta **PAGAMENTOS 🚀** (José) | La taxa con la que arranca el día | No |
| Durante el día | El cliente hace un Pix en reales y manda al grupo **2 fotos**: el comprobante del Pix y el QR boliviano a pagar. Escribe solo el monto en bolivianos, ej. «1001.28» | El cliente (o su encargado) | Reales que mandó y bolivianos a pagar | No |
| Durante el día | La empresa paga el QR desde su banco boliviano y responde con la foto del pago | PAGAMENTOS 🚀 | Bolivianos enviados (**67 de 67 = 100 %** salen de esas fotos) | No |
| Durante el día | Si el precio cambia, sale otro «❌2,25❌». Desde esa hora los pedidos van con el precio nuevo según la hora del mensaje en el chat (**496 de 500 = 99,2 %**; solo **4 de 500** excepciones en un día) | PAGAMENTOS 🚀 | Un bloque nuevo en la caja | No |
| En la oficina | Alguien marca en una lista de Pix recibidos de qué cliente es cada uno, ej. «helio», «marcos m 27-11» | Oficina (por confirmar quién hoy) | El «Bass» y el «extracto» | No |
| ~20:30 | Aviso de cierre: «⚠️estamos encerrando nossas operações por hoje⚠️» («estamos cerrando por hoy»). Lo manda **José** desde **PAGAMENTOS 🚀** (el mismo número que «Gamora», **269 de 275** cierres) | José | Nada; es la señal | **Sí: ahí empiezas** |
| 20:30 a ~22:00 | **Cerrar las cajas**: armar en el Excel la **CAIXA** del día de cada cliente, revisarla y mandarla a su grupo. No hay hora fija; el jefe calcula 1 a 1,5 horas | **Ronald** (desde el 01-12) | La CAIXA del día | **Sí** |
| Noche | La **empresa** escribe el saldo final (ej. «Devemos 1.580,08»; **140 de 191 = 73,3 %** la empresa y **0 de 155** los clientes de noche) y marca ✅ (**184 de 210 = 87,6 %**) | La empresa (y tú al cerrar) | El saldo pasa al día siguiente | **Sí**: revisar que coincida |

**Por qué importa hacerlo bien** (palabras del jefe): «tanto ellos nos pueden deber como nosotros podemos deber». Un error en la caja = pagarle de más a un cliente o cobrarle de menos.

## 3. Diccionario corto
- **Real (R$):** la moneda de Brasil. «R$ 500» = quinientos reales.
- **Pix:** transferencia instantánea de Brasil (como un QR Simple de aquí). El cliente manda la foto del comprobante: «Pix enviado R$ 500,00».
- **Taxa / precio:** cuántos bolivianos se pagan por cada real. Taxa 2,24 → R$ 500 × 2,24 = **1.120 Bs**. Cambia durante el día (se ha visto de 2,12 a 2,41).
- **Precio del cliente:** en el Excel se usa la **misma taxa publicada** para todos (**71 de 76 = 93,4 %** en Helio y **826 de 935 = 88,3 %** en otros **49** clientes). Si Helio escribe cuentas con **0,01** o **0,015** menos en su chat (**192 de 207 = 92,8 %**), es porque le cotiza más bajo a su cliente final y la diferencia queda a su favor en el saldo.
- **CAIXA («caja» en portugués):** el Excel del día de un cliente, por bloques, uno por cada precio. Columnas **ENVIOU** («envió»: reales que mandó) y **ENVIAMOS** («enviamos»: bolivianos que pagamos). Karito cierra siempre en este formato (**41 de 41 = 100 %**); en Karina viene corrida **1** columna a la derecha.
- **Hoja por cliente:** el otro Excel, en español: reales por precio a la izquierda, bolivianos enviados a la derecha y abajo la **diferencia** (si da 0, el día cerró justo). Helio y Carlos la usan en clientes clásicos (**37 de 48**). Existió una variante vieja llamada «cambio» (**34 de 811** archivos), pero ya no se usa (**0** en noviembre).
- **Saldo / SALDO DEVEDOR:** lo que queda debiendo una parte a la otra al final del día. En CAIXA coincide con lo escrito en el chat (**18 de 18** en Helio y **7 de 8** en Karina); en la hoja en español el saldo de ayer se arrastra en negativo o se suma/resta en WhatsApp.
- **SD ONTEM («saldo de ayer»):** el saldo de anoche, que se copia al empezar la caja de hoy (**8 de 8** días seguidos exactos en CAIXA). Ej.: anoche quedó 6.337,13; hoy se descuentan 371,14 → 5.965,99.
- **PAGAMENTOS 🚀 / Gamora:** la misma cuenta de la empresa, manejada por **José** (**269 de 275** cierres y **17 de 23** respuestas a «José» en 5 minutos o menos). Publica precios, paga QR y manda el aviso de cierre.
- **Equipo que verás en los grupos:** **Carlos Vargas** (el jefe/encargado operativo, autor en **548 de 807** Excel), **Helio** («sibie», **586** Excel editados), **Karito** (`+591 67281404`, cierra CAIXA), **Romer** y **Nicol** (verifican comprobantes repetidos o faltantes).
- **Bass:** lista diaria de todos los Pix que entraron a las cuentas de la empresa en Brasil (nexus, nrk, brito, bass, arven). Al lado de cada Pix se anota el cliente. Ej.: «R$ 150 · marcos m».
- **Extracto:** lo mismo, pero de la cuenta en el Banco do Brasil (**835 de 862 = 96,9 %** son depósitos en efectivo en cajero). Entra a las mismas columnas de reales que los Pix (**12 de 12 = 100 %** en Samuel).
- **Abiertos:** Pix que entraron sin cobrar todavía y pasan al día siguiente a la primera cotización; en meses anteriores **213 de 815 (26,1 %)** pasaron a un cliente en una mediana de **2 días**.
- **«verif»:** bloques de revisión por lotes (**366** filas en Bass y **66** en Banco do Brasil en noviembre; **0** pasaron a cliente). Falta saber qué destino final les da la empresa **(por confirmar)**.
- **«Doble» / «No es nuestro» / «Caiu»:** comprobante repetido (no se suma) / el Pix no llegó a la empresa (no se suma) / el Pix sí llegó («cayó»), ya se puede pagar.
- **«Do saldo»:** el cliente pide que le paguen con su saldo a favor, sin mandar un Pix nuevo. Ej.: tiene 500 Bs a favor y pide «300 do saldo» → le quedan 200.
- **«Qr vencido»:** no se pudo pagar; el cliente manda otro QR (no es un pedido nuevo).

## 4. Lo que ya sabe hacer el programa
- **CAIXA:** en Helio ya lee solo el precio de la mañana (**14 de 14** saludos exactos), lee montos al pie de la foto del QR y llega al **mismo saldo exacto (diferencia 0,00)** en **3** días completos (**03.09**, **12.09** y **21.10**), siempre que le des el saldo de ayer. En los demás días ya se explicó al centavo cada diferencia (ajustes humanos o chat incompleto). Falta probarlo en Karina, Lidiane y Fernanda y en tus cierres de cada noche.
- **Hoja por cliente:** encuentra **109 de 110 (99,1 %)** reales (**13 de 18** hojas iguales; **0 de 5** diferencias son errores del programa), pone bien **88 de 88 (100 %)** precios por columna (**7 de 9** totales exactos al centavo) y armó **Yanailde 28.11** completa y exacta. Falta conectarle la lectura automática de fotos QR para los clientes que no escriben el monto en texto.
- **Etiquetar el Bass:** con las fotos del chat e historial acierta **322 de 342 (94,2 %)** en días con chat completo (**97,3 %** de precisión); sin ver chats, solo con meses anteriores, acierta **4.643 de 8.136 (57,1 %)**.
- **Pantalla «Comparar»:** eliges tu caja del día y el chat del cliente, y te avisa si se te escapó algún pedido o Pix (probada por ahora en Helio).

## 5. Lo único que falta
- **Punto 13 (desde hoy):** comparar **tus propios cierres de cada noche** con el programa durante varios días seguidos, leyendo solo los grupos del día, hasta ver que cuadran sin sorpresas en clientes distintos. Con eso la idea queda cerrada de punta a punta para planificar el sistema completo.

## 6. Preguntas que siguen abiertas para el jefe
De las 9 dudas iniciales, **5** ya se respondieron con los datos. Solo quedan **4** abiertas (para preguntar juntas cuando haga falta):
- **«verif»:** qué pasa al final con los pagos marcados así (**366** en Bass y **66** en Banco do Brasil en noviembre): ¿se devuelven, se pagan por fuera o siguen en revisión?
- **Listas de Pix hoy:** de qué sistema bajan el Bass de cada cuenta y quién llena hoy el Bass y el extracto del Banco do Brasil en las hojas compartidas.
- **Adriano (26-11):** hay un Pix de **R$ 100** anotado «adriano» en el Bass que no entró a su hoja. ¿Fue un error o pasó a otro día?
- **Marcos Meza (27-11):** hay **2** Pix distintos de **R$ 150** anotados «marcos m» en el Bass y solo uno entró a su hoja. ¿Adónde fue el otro?
