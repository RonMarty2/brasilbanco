# Corrección (vuelta 2) — App 2 Hoja por cliente
Claude corrió las pruebas: 5 de 5 pasan (Yanailde 28.11 exacto). Corrige SOLO esto, sin cambiar cifras que hoy pasan:
1. Quita el parche global `lc.glob.glob = ...`: pasa la lista de archivos como argumento o usa una función local.
2. `payload.chat`: acepta solo un NOMBRE de archivo dentro de `RONALD/_chats/` (nada de rutas libres). Quita los parámetros extra no pedidos de `POST /api/hoja/armar` salvo `dia`, `cliente` y archivo de hoja real subido.
3. `_detectar_pagos_qr_sin_texto`: cuando hay montos con texto Y una ráfaga de fotos QR de PAGAMENTOS, los QR sobrantes sin texto deben quedar como POR CONFIRMAR (no perderse). Agrega un test chico con un chat inventado MARCADO como ejemplo.
4. `saldo_ayer`: si el cliente no escribió hoy, igual se busca el último saldo en días anteriores; no fuerces el signo con `-abs()`, respeta el signo del chat.
5. Año: tómalo del nombre o fecha del archivo, no fijo 2026. Fecha por defecto en hoja.js en hora de Bolivia (UTC-4), no UTC.
6. Errores en pantalla en lenguaje simple («No encontré el chat de ese cliente»), sin rutas ni nombres de archivos .py. Quita la cabecera Authorization en hoja.js.
7. Escribe RESPUESTA.md (máx. 30 líneas: qué cambiaste).
