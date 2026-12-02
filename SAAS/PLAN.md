# Plan completo del programa del negocio (01-12-2026, noche)

## 1. La idea en 3 líneas
Un solo programa para toda la casa de cambio, con una pantalla distinta para cada puesto de trabajo, que lee chats, fotos de comprobantes y extractos para armar las listas y cajas del día.
Cada persona revisa lo que el programa propone, corrige lo marcado como dudoso y da su aprobación antes de enviar o pagar nada.
**Hoy solo planificamos:** empezamos a construir después de comprobar que la caja del programa cuadra con la tuya varios días seguidos (prueba que arranca esta noche).

## 2. Quién lo usa y qué ve cada uno

| Puesto (quién lo ocupa hoy) | Qué hace hoy a mano | Qué haría el programa | Qué sigue haciendo la persona |
|---|---|---|---|
| **Jefe / encargado operativo** — Carlos Vargas (autor en 548 de 807 planillas; cargo legal formal **(por confirmar)**) | Revisa cierres, corrige diferencias, coordina pagos y cierra cajas cuando hace falta. | Muestra un tablero con los ~70 grupos: qué cajas ya cerraron, saldos a favor o en contra y alertas de errores o repetidos. | Decidir excepciones, autorizar accesos del equipo y dar el visto bueno final del día. |
| **Pagos y atención** — José, desde PAGAMENTOS 🚀 / Gamora (269 de 275 cierres) | Publica el precio de la mañana y los cambios, revisa comprobantes, paga los QR en bolivianos y manda el aviso de cierre (~20:30). | Avisa al instante si un Pix ya «cayó» en el banco (semáforo verde, amarillo o rojo), alerta si el comprobante está repetido y registra cada foto QR pagada. | Publicar precios, hacer los pagos reales desde el banco boliviano y cerrar la jornada en los grupos. |
| **Quien anota los Pix (Bass)** — **(por confirmar con el jefe)** quién etiqueta hoy en hojas compartidas (Nicol y Romer revisan «abiertos») | Anota a mano de qué cliente es cada Pix recibido en las cuentas de Brasil y separa los pagos sin cobrar («abiertos»). | Propone el cliente de cada Pix cruzando las fotos de los grupos con el historial de pagadores y lista los «abiertos» del día anterior. | Revisar los pocos Pix dudosos o nuevos y confirmar la lista del día. |
| **Quien saca el extracto del Banco do Brasil** — **(por confirmar con el jefe)** quién baja y pega el extracto hoy | Entra al portal del banco, copia los depósitos del día (casi todos en efectivo en cajero) a las hojas compartidas y anota el cliente al lado. | Lee la tabla que la persona ya abrió en su pantalla con un clic (sin claves ni entrar solo) y propone el cliente de cada depósito. | Abrir el banco con su propia clave, pulsar el botón de lectura y revisar los depósitos dudosos. |
| **Quien cierra cajas** — **Ronald** (CAIXA de la noche desde el 01-12, ~20:30 a ~22:00, de 1 a 1,5 horas); Helio (586 planillas editadas) y Carlos arman hojas en español; Karito cerraba CAIXA (41 de 41) | Junta los Pix y pagos QR del chat, ordena por bloques de precio, arrastra el saldo de ayer, revisa el total y manda la caja y el saldo al grupo. | Arma la caja de cada grupo con movimiento del día, compara contra lo anotado y resalta en «POR CONFIRMAR» lo dudoso junto a su foto. | Revisar los casos marcados, aprobar el saldo final, enviar la caja al grupo y marcar ✅. |

## 3. Lo que ya tenemos construido y sirve

| Pieza | Qué hace | Estado probado (con cifras reales) | ¿Entra tal cual o se ajusta? |
|---|---|---|---|
| **Programa central (registros, cruces y hojas compartidas)** | Guarda comprobantes, cruza pagos con un semáforo (coincidencia exacta, empate, sin hallar o alerta de repetido) y actualiza hojas en la nube. | Construido como base lista para adaptar; todavía sin cifra de prueba real con los ~70 grupos de NC Vargas. | **Se ajusta:** adaptarlo a las cuentas, saldos y bloques de precio del negocio. |
| **Lector de fotos con inteligencia artificial (y prueba de etiquetas)** | Lee montos de comprobantes Pix y fotos QR bolivianas y sugiere a qué cliente pertenece cada pago. | Probado en 1.080 archivos de 8 chats: **67 de 67 (100 %)** pagos en bolivianos desde fotos QR y **322 de 342 (94,2 %, precisión 97,3 %)** etiquetas de Pix con chat completo. | **Se ajusta:** armar el ayudante definitivo de etiquetas, conectar fotos QR sin texto y corregir centavos sin coma de Mercado Pago. |
| **App de celular para compartir comprobantes** | Recibe fotos enviadas directo desde WhatsApp, muestra 4 pestañas (Escaneo, Espera, Extractos, Historial) y deja desempatar o confirmar con un toque. | Construida como prueba inicial; todavía sin cifra de prueba real con el equipo de NC Vargas. | **Se ajusta:** conectarla a la lista real de clientes y probarla con José y oficina. |
| **Extensión del navegador para leer el banco** | Lee la tabla del extracto que la persona ya tiene abierta en pantalla y la envía al programa con un botón. **Nunca guarda claves ni entra sola al banco.** | Construida para tablas de bancos brasileños (como Itaú o Bradesco); sin cifra de prueba real todavía con Banco do Brasil. | **Se ajusta:** adaptarla al formato del Banco do Brasil (**835 de 862 = 96,9 %** depósitos en cajero) y demás cuentas. |
| **Armador y comparador de CAIXA** | Arma la caja nocturna desde el chat y avisa si falta algún pedido o Pix frente a tu caja hecha a mano. | En Helio: **3 días exactos al centavo (diferencia 0,00)** (03.09: 93 de 93 Pix y 95 de 95 pedidos; 12.09: 72 de 72 Pix; 21.10: 68 de 68 Pix y 66 de 66 pedidos) y **14 de 14** saludos exactos. | **Se ajusta:** cubrir otros clientes (Karina viene corrida 1 columna a la derecha) y arrastrar solo el saldo de ayer. |
| **Armador de hoja por cliente (en español)** | Ordena reales por precio, calcula totales y arma la hoja en español del cliente. | **109 de 110 (99,1 %)** reales hallados (**13 de 18** hojas iguales; **0 de 5** errores del programa), **88 de 88 (100 %)** precios exactos y **1 día completo exacto** (Yanailde 28.11). | **Se ajusta:** sumarle la lectura de fotos QR cuando el cliente no escribe el monto en texto. |
| **Grabador de pantalla de PC y celular** | Graba pasos, pantalla y voz para documentar cómo trabaja una persona. | Probado en PC y celular (no probado en app de banco real porque el banco puede tapar la pantalla). | **Solo de apoyo:** sirve para aprender tareas nuevas; no forma parte del programa diario. |

## 4. Qué se automatiza y qué no

| Tarea del día | Nivel | Acierto comprobado | Qué hace la persona |
|---|---|---|---|
| **Precio de la mañana y cambios del día** | Automático (avisa si falta saludo) | **14 de 14** saludos exactos; mismo precio en 8 grupos (**38 de 38** mañanas y **137 de 137** cambios); cambios por hora del chat **496 de 500 (99,2 %)** (gana **20 de 21 = 95,2 %** frente a la hora del comprobante). | Solo escribir el precio si un día no hubo saludo en el chat (4 días sin saludo rescatable). |
| **Etiquetar Pix al cliente (Bass)** | Con revisión | **322 de 342 (94,2 %, precisión 97,3 %)** con fotos del chat e historial (**4.643 de 8.136 = 57,1 %** solo con historial sin chats). | Revisar el **5,8 %** restante (**20 de 342**): pagadores nuevos sin foto o montos repetidos. |
| **Pagos «abiertos» y «verif»** | Con revisión («verif» a mano hasta confirmar) | En meses previos, **213 de 815 (26,1 %)** abiertos pasaron a cliente en una mediana de **2 días** y **227 de 815 (27,9 %)** a «verif» o uso interno (**440 de 815 = 54,0 %** explicados); en noviembre, **46 de 255 (18,0 %)** pasaron a cliente. | Aprobar el cruce de abiertos del día siguiente y decidir manualmente los lotes «verif» (**366** en Bass y **66** en Banco do Brasil en noviembre; **0** pasaron a cliente). |
| **Extracto del Banco do Brasil** | Con revisión (apertura del banco a mano) | **835 de 862 (96,9 %)** son depósitos en cajero, **800 de 862 (92,8 %)** se etiquetan a la derecha y **12 de 12 (100 %)** en Samuel entran igual que los Pix. | Entrar al banco con su clave, pulsar la extensión para leer la pantalla y confirmar etiquetas dudosas. |
| **Hoja por cliente (en español)** | Con revisión | **109 de 110 (99,1 %)** reales, **88 de 88 (100 %)** precios (**7 de 9** totales exactos), **67 de 67 (100 %)** pagos bolivianos desde fotos QR y **1** día completo exacto (Yanailde 28.11). | Revisar pagos QR sin texto (hasta conectar su lectura) y aprobar la hoja antes de enviarla. |
| **CAIXA nocturna** | Con revisión | **3 días exactos al centavo** en Helio; reglas y pagos comprobados **100 %** en Karina (**36 de 36**), Lidiane (**13 de 13**, saldos exactos al centavo) y Fernanda (**14 de 14**). | Revisar lo marcado «POR CONFIRMAR» junto a su foto y aprobar la caja. |
| **Saldo final y ✅** | Con revisión (envío y marca a mano) | La empresa escribe el saldo **140 de 191 (73,3 %)** veces (**0 de 155** clientes de noche) y pone ✅ **184 de 210 (87,6 %)**; el saldo de ayer coincide **8 de 8** días seguidos (y **18 de 18** Helio, **7 de 8** Karina con el chat). | Confirmar el número final, mandarlo al grupo de WhatsApp y poner el ✅ a mano. |

**Siempre a mano (nunca automático):** entrar a los bancos, hacer transferencias o pagar QR, y escribir o responder en los grupos de WhatsApp. *(La variante vieja «cambio» no se programa: ya está en desuso, 0 archivos en noviembre.)*

## 5. Orden de construcción por etapas
Regla general para todas las etapas: **el programa reemplaza el trabajo a mano solo después de dar el mismo resultado 5 días seguidos.**

1. **Etapa 1 — Tu ayuda para el cierre de cada noche (Ronald):**
   Arma la CAIXA de todos los grupos con movimiento del día, compara contra tu caja y marca en «POR CONFIRMAR» lo dudoso junto a su foto.
   - *Qué ganas:* cierras en menos tiempo (hoy 1 a 1,5 horas desde las ~20:30) y detectas antes cualquier monto escapado.
   - *Qué hace falta antes:* validar tus cierres de cada noche en varios clientes, arrastrar solo el saldo de ayer y cubrir el formato corrido 1 columna de Karina.
   - *Se da por buena:* **5 días seguidos iguales** al centavo frente a tus cajas hechas a mano.
2. **Etapa 2 — Hoja por cliente completa (en español):**
   Arma la hoja estándar que usan Helio y Carlos (514 hojas históricas; 37 de 48 cierres clásicos), leyendo también los pagos QR que vienen solo en imagen.
   - *Qué gana la empresa:* automatiza el segundo gran formato de cierre diario con las mismas reglas probadas.
   - *Qué hace falta antes:* conectar la lectura automática de fotos QR sin texto y que Etapa 1 ya cuadre.
   - *Se da por buena:* **5 días seguidos iguales** a las hojas armadas a mano en varios clientes.
3. **Etapa 3 — Etiquetar Pix (Bass), extracto del Banco do Brasil y «abiertos»:**
   Une la extensión del navegador (cuando la persona abre el banco) con la sugerencia automática de cliente para cada Pix y el seguimiento de pagos «abiertos» del día anterior.
   - *Qué gana la empresa:* ahorra horas de etiquetado manual diario y reduce pagos olvidados o duplicados.
   - *Qué hace falta antes:* confirmar con el jefe quién lleva hoy Bass y extracto, de qué sistema baja cada cuenta y qué se hace al final con «verif».
   - *Se da por buena:* **5 días seguidos iguales** a las listas revisadas a mano por la oficina.
4. **Etapa 4 — Vista en tiempo real para pagos (José / PAGAMENTOS 🚀):**
   Activa la app de celular y el semáforo de pagos (verde, amarillo, rojo y alerta de repetido) durante el día.
   - *Qué gana la empresa:* confirma en segundos si un Pix llegó y frena comprobantes repetidos o que no son de la empresa.
   - *Qué hace falta antes:* Etapa 3 probada y permiso del jefe para usarla en paralelo con José y el equipo.
   - *Se da por buena:* **5 días seguidos** usando el semáforo en paralelo sin diferencias frente al control actual.
5. **Etapa 5 — Tablero del jefe y acceso en internet con clave:**
   Pone el programa en internet con usuario y contraseña por puesto, para que Carlos Vargas y el equipo vean cierres y saldos desde PC o celular.
   - *Qué gana la empresa:* control completo de los ~70 grupos desde un solo lugar, sin perseguir archivos por chat.
   - *Qué hace falta antes:* Etapas 1 a 4 aprobadas, lista de personas y permisos, y autorización tuya y del jefe para subir datos a la nube.
   - *Se da por buena:* **5 días seguidos** cerrando la jornada completa desde el tablero sin diferencias con los grupos.

## 6. Lo que falta saber antes de construir
De 13 puntos del negocio ya comprobamos **12** (y de 9 preguntas iniciales al jefe, **5** ya se respondieron con datos). Solo queda abierto:
- **Tus cierres de cada noche (punto 13):** comparar tus cajas reales con el programa varios días seguidos, leyendo solo los grupos con movimiento del día, en clientes distintos.
- **Lectura de fotos QR sin texto:** conectarla a la hoja por cliente para los pagos donde el cliente solo manda imagen (ej. Marcos Meza 08.09: 7 de 10 en texto y 3 solo en foto; Yanailde 10.10: 5 de 7).
- **4 preguntas abiertas para el jefe** (para hacerlas juntas cuando toque):
  1. **«verif»:** qué destino final tienen esos lotes (**366** en Bass y **66** en Banco do Brasil en noviembre; **0** pasaron a cliente): ¿se devuelven, se pagan por fuera o siguen en revisión?
  2. **Quién llena hoy Bass y extracto (por confirmar con el jefe):** desde qué sistema bajan el Bass de cada cuenta y qué persona llena hoy Bass y Banco do Brasil en las hojas compartidas.
  3. **Adriano (26-11):** hay un Pix de **R$ 100** anotado «adriano» en el Bass que no entró a su hoja — ¿fue error o pasó a otro día?
  4. **Marcos Meza (27-11):** hay **2** Pix distintos de **R$ 150** anotados «marcos m» en el Bass y solo uno entró a su hoja — ¿adónde fue el otro?

## 7. Riesgos y candados de seguridad
- **Dinero real:** un monto mal leído hace pagar de más o cobrar de menos (palabras del jefe: «tanto ellos nos pueden deber como nosotros podemos deber»). Todo lo dudoso queda «POR CONFIRMAR»; el programa nunca adivina ni inventa.
- **Nada se manda sin OK humano:** ninguna caja, saldo ni mensaje sale a un cliente o grupo sin que una persona lo revise y lo envíe.
- **WhatsApp solo se lee:** el programa nunca escribe en los grupos y no se conecta con programas no autorizados que puedan hacer bloquear el número de la empresa.
- **Claves de banco nunca:** el programa jamás guarda contraseñas bancarias ni entra solo al banco; la persona abre su sesión y decide cuándo leer la tabla en pantalla.
- **Datos de clientes protegidos:** comprobantes, nombres y montos se quedan en tu computadora hasta que tú y el jefe aprueben subirlos con clave. Si falta una foto sin descargar o se borró un mensaje, el hueco se completa a mano.

## 8. Decisión para Ronald
¿Aprobamos este plan por etapas para construir recién cuando se cumpla la prueba real?
- **A (recomendada):** seguir comparando tus cierres de cada noche hasta lograr **5 días seguidos iguales**, y recién ahí construir la **Etapa 1** (tu ayuda nocturna) mientras juntamos las 4 preguntas para el jefe.
- **B:** empezar a construir ya todas las pantallas antes de lograr los 5 días iguales, sabiendo que habría que rehacer partes si salen casos nuevos en otros clientes.
