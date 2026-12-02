# BORRADOR · Encargo: App 4 — PAGOS EN VIVO (José, cuenta PAGAMENTOS 🚀 / «Gamora»)

> BORRADOR del copiloto (01-12). No lanzar hasta que Ronald conteste las «PREGUNTAS PARA RONALD» del final y la App 3 (Pix/BB/abiertos) pase sus tests: esta app usa lo que la App 3 arma.

Lee primero: SAAS/PLAN.md fila «Pagos y atención» (sección 2) y Etapa 4; `RONALD/EL_NEGOCIO_EXPLICADO.md` §2 (el día paso a paso); `RONALD/PUESTOS_Y_ABIERTOS.md` (Duda 1: Gamora = José = PAGAMENTOS 🚀); `LO_QUE_FALTA_APRENDER.md` puntos 1, 11 y 12.

## Qué hace José (comprobado en los archivos)
- Maneja la cuenta **PAGAMENTOS 🚀** (= «Gamora»; 269 de 275 avisos de cierre; 17 de 23 «José» respondidos por esa cuenta en ≤5 min; audio del jefe 01-12 07:29).
- Mañana: publica «Bom dia amigos e clientes!» con la **tasa del día** en los ~70 grupos (misma tasa en todos: Helio 38/38 mañanas = 100 %). Cambios en el día: «❌2,25❌» (137/137 iguales en todos los grupos).
- Durante el día: el cliente manda 2 fotos (Pix en R$ + QR boliviano) y el monto en Bs; **José paga el QR desde el banco boliviano y responde con la foto del pago** (67/67 = 100 % de ENVIAMOS salen de esas fotos).
- ~20:30: manda «⚠️estamos encerrando nossas operações por hoje⚠️»; ahí empieza el cierre de cajas (Ronald).
- NO es el cliente `JOSE ALBERTO` (grupo «JOSÉ ALBERTO - NC VARGAS»): ese es un cliente más.

## Qué construir (sobre la copia)
1. `backend/pagos_jose.py` (router `/api/pagos/`), solo lee y propone:
   a. **Tasa vigente**: para un día y una hora, la tasa del último «Bom dia…»/«❌…❌» de PAGAMENTOS 🚀 en los chats (regla ya probada: 496/500 = 99,2 %). Reusa la lógica de `llenar_caixa.py`/`llenar_cliente.py`, no la reescribas.
   b. **Cola de pedidos por grupo**: cada pedido del cliente (Pix R$ + QR + monto Bs, desde chat y `_ocr.csv`) emparejado con la foto de pago QR de PAGAMENTOS 🚀. Estados: PAGADO (foto de pago con el mismo monto en Bs), FALTA PAGAR, POR CONFIRMAR (foto sin texto legible o monto distinto).
   c. **Semáforo del Pix** de cada pedido: VERDE (el Pix ya está en el Bass/extracto del día, vía la App 3 `backend/pix_bb.py`), AMARILLO (dos o más Pix posibles), ROJO (no aparece), y **ALERTA REPETIDO** (mismo comprobante — mismo monto, fecha-hora y pagador, o mismo id Pix — ya usado en otro pedido o día). Puede reusar `backend/reconciler.py::analizar_conciliacion_voucher` SOLO leyendo, sin escribir en `remesas.db`.
   d. **Antes del cierre**: lista de grupos con pedidos FALTA PAGAR o POR CONFIRMAR, para que José los vea antes de mandar el aviso de las ~20:30.
2. `frontend_pwa/pagos.html` + `pagos.js`: pantalla de celular: arriba la tasa vigente y su hora; luego la cola por grupo con su semáforo; botón «¿llegó este Pix?» (buscar por monto/hora); la lista «antes de cerrar». Sin botones que paguen o escriban en WhatsApp.
3. `backend/tests/test_pagos_jose.py`, con días reales ya comprobados:
   - Pagos QR: `KARINA 30.11` 36/36, `FERNANDA MARIA 30.11` 14/14, `LIDIANE 30.11` 13/13, `YANAILDE 30.11` 3/3 y `YANAILDE 28.11` 1/1 → el test debe dar «x de 67» PAGADO igual a la columna ENVIAMOS de esas CAIXA (meta: 67/67).
   - Tasa por hora: los 6 días completos de `LO_QUE_FALTA_APRENDER.md` punto 12 → meta ≥ 496/500.
   - Semáforo: 27, 28 y 30 nov contra el Bass de esos días → «x de y» VERDE correctos (base: 322/342 de la App 3).
   - Repetido: un mismo comprobante metido dos veces en la prueba → sale ALERTA REPETIDO (caso armado y MARCADO como ejemplo en la carpeta de tests, no dato real); y los mensajes «Doble» de Romer/Nicol en los chats ago–oct → «x de y» detectados.
   - Antes del cierre: un día sin pedidos abiertos → lista vacía sin error.

## Datos de entrada reales
- Chats: `RONALD/_chats/*.txt` (8 grupos) y `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos\` (23/11–01/12, fotos + `_ocr.csv` de `ocr_fotos.py`; Pix con `pix_de_ocr.py`).
- Bass/extracto/abiertos: lo que entrega la App 3 (`backend/pix_bb.py`).
- CAIXA reales de 28 y 30 nov (para comparar en los tests).

## Salida
- JSON por día en `SAAS/salidas/<aaaa-mm-dd>/pagos/<grupo>.json` (tasa vigente por bloque, pedidos con estado y semáforo, alertas). Documenta el formato al inicio de `pagos_jose.py` (una línea por campo): el Tablero del jefe (App 5) lo leerá después.

## Archivos propios (solo estos)
`backend/pagos_jose.py`, `frontend_pwa/pagos.html`, `frontend_pwa/pagos.js`, `backend/tests/test_pagos_jose.py`, carpeta `backend/tests/ejemplos_pagos/` y `SAAS/salidas/*/pagos/`.

## Lo que NO toca
- `backend/main.py`, `frontend_pwa/index.html`, `app.js`, `backend/remesas.db` (no escribe), nada de `RONALD/_analisis/` (solo importa), ni los archivos de las apps 1, 2, 3 y 5 (`cierre*`, `hoja_cliente*`, `pix_bb*`/`pix.*`, `tablero*`/`jefe.*`).
- No paga, no entra al banco, no escribe ni manda nada en WhatsApp (WhatsApp = SOLO LEER). No cambia la tasa: solo la lee del chat.

## Reglas comunes (para que varias apps se construyan a la vez sin pisarse)
- Toca SOLO tus archivos nuevos (arriba). NO edites `backend/main.py`, `frontend_pwa/index.html`, `app.js` ni nada de `RONALD/_analisis/` (otra tarea los conecta después). Tu módulo expone un `APIRouter` de FastAPI con prefijo propio; tu pantalla es una página HTML propia (con su .js) que llama a esas rutas.
- Raíz del proyecto (donde está `RONALD/`) = variable de entorno `BRASILBANCO_RAIZ`, o la carpeta padre de `backend`.
- REUSA los scripts ya probados de `RONALD/_analisis/` (importar o subprocess); no reescribas sus reglas.
- Nada envía mensajes, paga ni entra a bancos: solo arma, propone y muestra. Español neutro, trato de tú, sin palabras de programador en pantalla.
- La terminal está bloqueada: los tests los corre el control al final. La salida de la prueba empieza con un RESUMEN de 60 líneas o menos («x de y»).
- Entrega (RESPUESTA.md, máx. 60 líneas): archivos creados, rutas de la API, resultado esperado de los tests, qué quedó sin hacer.

## PREGUNTAS PARA RONALD (no salen de los archivos)
1. **¿José vería esta pantalla durante el día, o por ahora solo tú/la oficina?** El plan pide permiso del jefe para usarla «en paralelo con José» (Etapa 4).
   - A) Por ahora solo tú y la oficina la usan para revisar; a José se le muestra cuando salga igual 5 días. **(Recomendada: no necesita permiso del jefe para empezar.)**
   - B) Se le pide ya al jefe que José la use en paralelo desde el celular.
2. **¿Cuándo se «paga» un pedido: José espera a que el Pix entre al banco, o paga apenas llega el comprobante?** Cambia qué tan fuerte avisa el semáforo ROJO.
   - A) Paga apenas llega el comprobante y la Conferencia (Romer/Nicol) revisa después → el semáforo es un aviso, no un freno. **(Recomendada: es lo que muestran los chats, donde «No llego»/«Doble» llegan después del pago.)**
   - B) Espera a que el Pix «caiga» → el ROJO significa «no pagar todavía».
3. **¿Desde qué banco boliviano paga José los QR?** (Las fotos de pago muestran Banco Económico, pero no sabemos si es el único.)
   - A) Leer todas las fotos de pago sin importar el banco y marcar el banco que salga. **(Recomendada: no hace falta preguntarle al jefe.)**
   - B) Preguntar al jefe la lista de cuentas de pago y limitar la lectura a esas.
