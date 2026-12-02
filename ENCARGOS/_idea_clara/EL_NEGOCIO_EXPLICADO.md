# El negocio explicado (para alguien que empieza hoy)
> 01-12-2026. Se actualiza cada vez que aprendemos algo. Lo dudoso dice **(por confirmar)**.

## 1. El negocio en 3 frases
- Personas y comercios **en Brasil** necesitan pagar cosas **en Bolivia**. Le mandan **reales** (la moneda de Brasil) a NC Vargas desde su banco, con una transferencia instantánea llamada **Pix**.
- NC Vargas paga por ellos **en bolivianos**, en Bolivia, escaneando el código QR de la cuenta boliviana que el cliente le pasa.
- La empresa gana con el **precio del real** (la «taxa»): compra los reales un poco más barato de lo que los vende. Ejemplo: si hoy el real «vale» 2,24 Bs, por R$ 1.000 el cliente recibe 2.240 Bs.

## 2. Un día real, paso a paso
Cada cliente tiene **su propio grupo de WhatsApp** con la empresa (hay unos 70; lo confirmó la empresa el 01-12). Todo el día pasa por esos grupos.

| Hora | Qué pasa | Quién | Qué se anota | ¿Te toca? |
|---|---|---|---|---|
| Mañana | Saludo «Bom dia amigos e clientes!» y, en la línea de abajo del mismo mensaje, el **precio con el que arranca el día** (ej. 2,24). Si el precio cambia más tarde, sale escrito así: «❌2,25❌» | La cuenta **PAGAMENTOS 🚀** de la empresa | La taxa con la que arranca el día | No |
| Durante el día | El cliente hace un Pix en reales y manda al grupo **2 fotos**: el comprobante del Pix y el QR boliviano a pagar. Escribe solo el monto en bolivianos, ej. «1001.28» | El cliente (o su encargado) | Reales que mandó y bolivianos a pagar | No |
| Durante el día | La empresa paga el QR desde su banco boliviano y responde con la foto del pago | PAGAMENTOS | Bolivianos enviados | No |
| Durante el día | Si el precio cambia, sale otro «❌2,25❌». Desde esa hora los pedidos van, casi siempre, con el precio nuevo (un día puede tener 3 o 4 precios). A veces la caja hecha a mano corta en otro momento (por confirmar por qué) | PAGAMENTOS | Un bloque nuevo en la caja | No |
| En la oficina | Alguien marca en una lista de Pix recibidos de qué cliente es cada uno, ej. «helio», «marcos m 27-11» | Por confirmar quién | El «Bass» y el «extracto» | No |
| ~20:30 | Aviso de cierre: «⚠️estamos encerrando nossas operações por hoje⚠️» («estamos cerrando por hoy»). Lo manda José desde el número **«Gamora»** (por confirmar si Gamora y PAGAMENTOS son el mismo) | José | Nada; es la señal | **Sí: ahí empiezas** |
| 20:30 a ~22:00 | **Cerrar las cajas**: armar en el Excel la **CAIXA** del día de cada cliente, revisarla y mandarla a su grupo. No hay hora fija; el jefe calcula 1 a 1,5 horas | **Ronald** (desde el 01-12) | La CAIXA del día | **Sí** |
| Noche | El cliente acepta con ✅ y queda escrito el saldo, ej. «Saldo 1.580,08» (por confirmar si lo escribe él o lo pides tú) | Cliente | El saldo pasa al día siguiente | Revisar que coincida |

**Por qué importa hacerlo bien** (palabras del jefe): «tanto ellos nos pueden deber como nosotros podemos deber». Un error en la caja = pagarle de más a un cliente o cobrarle de menos.

## 3. Diccionario corto
- **Real (R$):** la moneda de Brasil. «R$ 500» = quinientos reales.
- **Pix:** transferencia instantánea de Brasil (como un QR Simple de aquí). El cliente manda la foto del comprobante: «Pix enviado R$ 500,00».
- **Taxa / precio:** cuántos bolivianos se pagan por cada real. Taxa 2,24 → R$ 500 × 2,24 = **1.120 Bs**. Cambia durante el día (se ha visto de 2,12 a 2,41).
- **Precio del cliente:** algunos clientes grandes pagan un poco distinto a la taxa publicada. Ej. Helio: taxa 2,25 pero él trabaja a 2,24 (por confirmar la regla).
- **CAIXA («caja» en portugués):** el Excel del día de un cliente, por bloques, uno por cada precio. Columnas **ENVIOU** («envió»: reales que mandó) y **ENVIAMOS** («enviamos»: bolivianos que pagamos). Ej.: bloque 2,24 → ENVIOU R$ 500, ENVIAMOS 1.120 Bs.
- **Hoja por cliente:** otro Excel del mismo tipo, en español: reales por precio a la izquierda, bolivianos enviados a la derecha y abajo la **diferencia** (si da 0, el día cerró justo). Lo usan otros clientes.
- **Saldo / SALDO DEVEDOR:** lo que queda debiendo una parte a la otra al final del día. Ej. «Saldo 1.580,08».
- **SD ONTEM («saldo de ayer»):** el saldo de anoche, que se copia al empezar la caja de hoy. Ej.: anoche quedó 6.337,13; hoy se descuentan 371,14 → 5.965,99.
- **PAGAMENTOS («pagos»):** el nombre de la cuenta de la empresa que publica precios y paga.
- **Gamora:** el número desde el que José manda el aviso de cierre (por confirmar).
- **Bass:** lista diaria de todos los Pix que entraron a las cuentas que usa la empresa en Brasil (se llaman nexus, nrk, brito, bass, arven). Al lado de cada Pix alguien escribe a mano el cliente. Ej.: «R$ 150 · marcos m».
- **Extracto:** lo mismo, pero de la cuenta en el Banco do Brasil.
- **Abiertos:** Pix que entraron y todavía **nadie sabe de qué cliente son**.
- **«verif»:** marcado como «falta verificar» (por confirmar).
- **«Doble» / «No es nuestro» / «Caiu»:** comprobante repetido (no se suma) / el Pix no llegó a la empresa (no se suma) / el Pix sí llegó («cayó»), ya se puede pagar.
- **«Do saldo»:** el cliente pide que le paguen con su saldo a favor, sin mandar un Pix nuevo. Ej.: tiene 500 Bs a favor y pide «300 do saldo» → le quedan 200.
- **«Qr vencido»:** no se pudo pagar; el cliente manda otro QR (no es un pedido nuevo).

## 4. Lo que todavía no sabemos y lo que ya sabe hacer el programa
**No sabemos todavía (preguntas pendientes a la empresa):**
- De qué cliente es cada Pix: la empresa respondió que cada cliente tiene su grupo, así que el Pix es del cliente en cuyo grupo llegó el comprobante. Ahora estamos comprobando con los chats si eso alcanza para acertar todos.
- Si el precio cambia en el día, qué precio le toca exactamente a cada Pix.
- Quién llena las listas de Pix (Bass, extracto, abiertos) y cuándo un «abierto» pasa a un cliente.
- Dos Pix sueltos que no aparecen en las hojas (R$ 100 de Adriano el 26-11 y R$ 150 de Marcos Meza el 27-11).

**Lo que ya sabe hacer el programa** (ninguno completo todavía):
- **CAIXA de Helio:** a medias. Si le das el precio de la mañana y el saldo de ayer, en 2 días llegó al **mismo saldo final** que la hecha a mano (en uno de ellos, con algunas líneas distintas); en otros todavía no, sobre todo porque faltan fotos de comprobantes en el chat o se leen mal.
- **Hoja por cliente:** a medias. Pone bien los **reales** (13 de 18 hojas iguales; de 110 pagos, acierta 107); todavía no pone precios ni bolivianos enviados.
- **Bass, extracto, abiertos:** todavía no.
- Ya existe una pantalla **«Comparar»**: tú eliges tu caja del día y el chat del cliente, y te muestra en qué pedidos y montos el programa no coincide contigo. Por ahora solo sirve para Helio. Sirve para revisar tu trabajo de la noche.
