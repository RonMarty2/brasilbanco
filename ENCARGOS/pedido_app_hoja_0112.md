# Encargo: App 2 — HOJA POR CLIENTE (en español)

Lee primero: SAAS/PLAN.md Etapa 2 y `.claude/skills/llenador-planilla-cliente/SKILL.md`.

## Qué construir (sobre la copia)
1. `backend/hoja_cliente.py`: para un cliente y un día, arma su hoja estándar reusando `RONALD/_analisis/llenar_cliente.py`; devuelve reales por precio, totales en Bs, lista POR CONFIRMAR (pagos QR sin texto) y ruta del Excel. Router `/api/hoja/`.
2. `frontend_pwa/hoja.html` + `hoja.js`: elegir día y cliente → ver la hoja, las dudas y bajar el Excel.
3. `backend/tests/test_hoja.py`: Yanailde 28.11 (día completo exacto) y 2 hojas más de las 18 de prueba (`probar_18_hojas.py`).

## Reglas comunes (para que varias apps se construyan a la vez sin pisarse)
- Toca SOLO tus archivos nuevos (abajo). NO edites `backend/main.py`, `frontend_pwa/index.html`, `app.js` ni nada de `RONALD/_analisis/` (otra tarea los conecta después). Tu módulo expone un `APIRouter` de FastAPI con prefijo propio; tu pantalla es una página HTML propia (con su .js) que llama a esas rutas.
- Raíz del proyecto (donde está `RONALD/`) = variable de entorno `BRASILBANCO_RAIZ`, o la carpeta padre de `backend`.
- REUSA los scripts ya probados de `RONALD/_analisis/` (importar o subprocess); no reescribas sus reglas.
- Nada envía mensajes, paga ni entra a bancos: solo arma, propone y muestra. Español neutro, trato de tú, sin palabras de programador en pantalla.
- La terminal está bloqueada: los tests los corre el control al final. La salida de la prueba empieza con un RESUMEN de 60 líneas o menos («x de y»).
- Entrega (RESPUESTA.md, máx. 60 líneas): archivos creados, rutas de la API, resultado esperado de los tests, qué quedó sin hacer.
