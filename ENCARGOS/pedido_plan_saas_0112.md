# Encargo: PLAN COMPLETO del programa del negocio (SaaS) — 01-12-2026 noche

Ronald: «ahora armar el software saas o planifiquemos si ya sabemos todo sobre el negocio, automatización, todo lo que ya teníamos (por ejemplo lo de abrir las cuentas de los bancos)». Se decidió: PLANIFICAR ahora, construir después (cuando la caja del programa cuadre con la de Ronald varios días seguidos; eso empieza esta noche).

## Lee (fuentes)
1. `SAAS/PLAN.md` — el plan de esta mañana (11:03): pantallas en orden, riesgos, «meta ampliada» con las 4 condiciones de «todo claro».
2. `RONALD/EL_NEGOCIO_EXPLICADO.md` y `RONALD/SABEMOS_HACER.md` — al día (01-12 noche): puestos, horario del día, 6 tipos de Excel con su estado, preguntas al jefe abiertas.
3. `LO_QUE_FALTA_APRENDER.md` — 13 puntos y su estado.
4. `README.md` — lo que YA está construido: `backend/` (servidor, base de datos, lector de comprobantes con IA, motor de cruce, sincronización con Google Sheets), `frontend_pwa/` (app de celular que recibe comprobantes desde WhatsApp), `chrome_extension/` (lee el extracto del banco que la persona abre en pantalla; NO entra sola al banco), `capturador/`.
5. `AGENTES_DEL_NEGOCIO.md` — ayudantes por puesto (hechos / por crear).
6. `RONALD/WhatsApp Ptt 2026-12-01 at 07.29.54_TRANSCRIPCION.txt` — el jefe.

## Escribe SOLO `SAAS/PLAN.md` (reemplázalo entero; hay respaldo)
Para Ronald: «tú», español simple de Bolivia, sin palabras de programador, sin rutas ni nombres de scripts. Máximo 170 líneas. Secciones:
1. **La idea en 3 líneas.**
2. **Quién lo usa y qué ve cada uno** (vista por PUESTO): jefe (Carlos Vargas), PAGAMENTOS/José, quien anota los Pix (Bass), quien saca el extracto del banco, quien cierra cajas (Ronald). Por puesto: qué hace hoy a mano → qué haría el programa → qué sigue haciendo la persona (aprobar). Si un puesto no se sabe quién lo hace, dilo «(por confirmar con el jefe)».
3. **Lo que ya tenemos construido y sirve** (tabla: pieza · qué hace · estado probado con cifra de las fuentes · si entra tal cual o hay que ajustarla). Incluye la extensión que lee el extracto del banco abierto en pantalla y deja claro que el programa NO guarda claves ni entra solo al banco.
4. **Qué se automatiza y qué no** (tabla por tarea del día: precio de la mañana, etiquetar Pix al cliente, abiertos/verif, extracto, hoja por cliente, CAIXA nocturna, saldo y ✅): automático / con revisión / a mano, con la cifra de acierto de las fuentes.
5. **Orden de construcción por etapas** (4 a 6 etapas). Etapa 1 = la ayuda para el cierre de cada noche de Ronald (caja de todos los grupos con movimiento del día, armada para que él revise y mande). Para cada etapa: qué gana Ronald o la empresa, qué hace falta antes, y cuándo se da por buena (regla: reemplaza el trabajo a mano solo tras 5 días seguidos iguales).
6. **Lo que falta saber antes de construir** (solo lo abierto en las fuentes: preguntas al jefe, punto 13, lectura de fotos QR sin texto).
7. **Riesgos** (dinero real, datos de clientes, WhatsApp solo se lee, nada se manda sin OK humano, claves de banco nunca).
8. **Decisión para Ronald**: UNA, con A (recomendada) / B, en 3 líneas.

## Reglas duras
- Ninguna cifra que no esté en las fuentes (se comprobará con grep).
- No inventar piezas construidas: solo las que existen en las carpetas listadas.
- No toques ningún otro archivo.
- Respuesta final: lista de cifras usadas con su fuente, y lista de lo marcado «(por confirmar)».
