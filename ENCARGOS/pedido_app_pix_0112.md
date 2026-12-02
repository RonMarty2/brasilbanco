# Encargo: App 3 — ANOTAR PIX (Bass), EXTRACTO BANCO DO BRASIL y ABIERTOS (puesto de Conferencia: Romer y Nicol)

Lee primero: SAAS/PLAN.md Etapa 3, `RONALD/SABEMOS_HACER.md` y `LO_QUE_FALTA_APRENDER.md` puntos 2, 7 y 8.

## Qué construir (sobre la copia)
1. `backend/pix_bb.py`: (a) lee una lista de Pix del día (Bass, formato de los `bass dd-mm.xlsx`) y propone el cliente de cada Pix reusando `etiqueta_desde_grupos.py`/`cruce_cliente.py`, con nivel de seguridad; (b) lee el extracto del Banco do Brasil (tabla pegada o la que manda la extensión) y propone cliente por depósito; (c) arma los «abiertos» (Pix sin cliente que pasan al día siguiente) reusando `abiertos.py` y marca cuáles podrían ser de un cliente; (d) un LECTOR DE CSV GENÉRICO para el banco que manda su informe en CSV (todavía no sabemos cuál ni su formato): detecta columnas fecha/hora/monto/nombre por encabezado y si no puede, lo dice. Router `/api/pix/`.
2. `frontend_pwa/pix.html` + `pix.js`: pantalla de Conferencia: buscar un monto/hora («¿ya llegó este Pix?», «¿ya se cobró?»), lista del día con cliente propuesto y dudas, abiertos.
3. `backend/tests/test_pix.py`: con días de noviembre ya comprobados (27, 28 o 30 nov): al menos «x de y» etiquetas iguales a las anotadas a mano.

## Reglas comunes (para que varias apps se construyan a la vez sin pisarse)
- Toca SOLO tus archivos nuevos (abajo). NO edites `backend/main.py`, `frontend_pwa/index.html`, `app.js` ni nada de `RONALD/_analisis/` (otra tarea los conecta después). Tu módulo expone un `APIRouter` de FastAPI con prefijo propio; tu pantalla es una página HTML propia (con su .js) que llama a esas rutas.
- Raíz del proyecto (donde está `RONALD/`) = variable de entorno `BRASILBANCO_RAIZ`, o la carpeta padre de `backend`.
- REUSA los scripts ya probados de `RONALD/_analisis/` (importar o subprocess); no reescribas sus reglas.
- Nada envía mensajes, paga ni entra a bancos: solo arma, propone y muestra. Español neutro, trato de tú, sin palabras de programador en pantalla.
- La terminal está bloqueada: los tests los corre el control al final. La salida de la prueba empieza con un RESUMEN de 60 líneas o menos («x de y»).
- Entrega (RESPUESTA.md, máx. 60 líneas): archivos creados, rutas de la API, resultado esperado de los tests, qué quedó sin hacer.
