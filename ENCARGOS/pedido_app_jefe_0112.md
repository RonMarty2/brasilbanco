# Encargo: App 5 — TABLERO DEL JEFE (Carlos Vargas)

Lee primero: SAAS/PLAN.md secciones 2 y Etapa 5.

## Qué construir (sobre la copia)
1. `backend/tablero.py`: junta por día lo que dejan las otras apps (cajas armadas: carpeta `SAAS/salidas/<aaaa-mm-dd>/cierre/*.json`, si no existe muestra vacío) y da: grupos con movimiento, cuáles cerraron, saldo a favor/en contra por grupo y total, cantidad de dudas, avisos de comprobante repetido. Router `/api/jefe/`. Define y documenta en el archivo el formato JSON que espera (una línea por campo).
2. `frontend_pwa/jefe.html` + `jefe.js`: tablero simple: semáforo por grupo, totales arriba, filtro por día.
3. `backend/tests/test_tablero.py`: con 3 JSON de ejemplo inventados MARCADOS como ejemplo en la carpeta de tests (no datos reales): totales correctos y día vacío sin error.

## Reglas comunes (para que varias apps se construyan a la vez sin pisarse)
- Toca SOLO tus archivos nuevos (abajo). NO edites `backend/main.py`, `frontend_pwa/index.html`, `app.js` ni nada de `RONALD/_analisis/` (otra tarea los conecta después). Tu módulo expone un `APIRouter` de FastAPI con prefijo propio; tu pantalla es una página HTML propia (con su .js) que llama a esas rutas.
- Raíz del proyecto (donde está `RONALD/`) = variable de entorno `BRASILBANCO_RAIZ`, o la carpeta padre de `backend`.
- REUSA los scripts ya probados de `RONALD/_analisis/` (importar o subprocess); no reescribas sus reglas.
- Nada envía mensajes, paga ni entra a bancos: solo arma, propone y muestra. Español neutro, trato de tú, sin palabras de programador en pantalla.
- La terminal está bloqueada: los tests los corre el control al final. La salida de la prueba empieza con un RESUMEN de 60 líneas o menos («x de y»).
- Entrega (RESPUESTA.md, máx. 60 líneas): archivos creados, rutas de la API, resultado esperado de los tests, qué quedó sin hacer.
