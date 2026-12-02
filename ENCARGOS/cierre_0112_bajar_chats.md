# Encargo · PRUEBA DE FUEGO 01-12 · bajar los chats del cierre de hoy (copiloto, 20:40)

Receta: ejecutor-agy (C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\skills\ejecutor-agy\SKILL.md) y caixa-diaria (brasilbanco\.claude\skills\caixa-diaria\SKILL.md).

## Qué pasa hoy
- 19:55-19:58 PAGAMENTOS mandó «⚠️estamos encerrando nossas operações por hoje⚠️» a todos los grupos: el día está CERRADO.
- Sibie (Helio) está mandando la CAIXA de cada grupo con movimiento como archivo «<GRUPO> 01.12.2026.xlsx» (LIDIANE 20:34, Yanailde ~20:30). Tarda hasta ~21:30.
- Nosotros armamos las nuestras SIN ENVIAR y comparamos con las de Sibie.

## Zona ÚNICA
El celular (`adb -s LNSWTCOZV8CABUSG`, adb: `capturador\herramientas\scrcpy\adb.exe`, herramientas `RONALD\_chats\_herramientas\ui.py` y `exp_con_fotos.py`) y la carpeta `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\`. NO tocas el programa ni `LO_QUE_FALTA_APRENDER.md`.

## WhatsApp: SOLO LEER. Nunca escribir, responder, reenviar ni borrar mensajes en ningún grupo.

## Pasos
1. Cada 2 min (sin tocar más de lo necesario) mira la lista de chats: un grupo está LISTO cuando ya llegó su «<NOMBRE> 01.12.2026.xlsx» de Sibie (o si ya pasaron las 21:45 y tuvo pedidos hoy).
2. Por cada grupo LISTO: «Exportar chat → Incluir archivos» (exp_con_fotos.py, vía Drive como en la mañana: relevo `_AGENTES_CENTRAL\relevos\8ef04de4.md`), bajar el zip al PC, comprobar `testzip()` y tamaño ANTES de extraer, y extraer en `cierre_01-12\<GRUPO>\chat\`. Copia el Excel de Sibie a `cierre_01-12\<GRUPO>\sibie\`. Máx 3 reintentos; nunca borrar un zip sin comprobarlo.
   - **REGLA GENERAL DE EXTRACCIÓN (01-12, 21:37, pedido del copiloto/Ronald):** NO filtrar los archivos (especialmente PDFs) por la fecha en el nombre (`20261201`). Varios bancos y clientes nombran sus PDFs sin fecha o con otro formato (`Inter.pdf`, `Comprovante-82.pdf`, `sicredi_*.pdf`, `comprovante2026-12-01_*.pdf`, `comprovante_picpay_PIX_01122026*.pdf`, `Comprovante_20261130_163048.pdf`) y quedaron omitidos en `LIDIANE`, `YANAILDE` y `SAMUEL` pese a estar dentro de `_tmp\<GRUPO>.zip`. **Extraer siempre TODO archivo nombrado en `(archivo adjunto)` dentro de las líneas del día (`1/12/2026, ...`) del `.txt` exportado** (independientemente de su nombre o extensión: `.pdf`, `.jpg`, `.jpeg`, `.png`, `.xlsx`), y copiar a `sibie\` cualquier Excel del día tanto `dd.mm.aaaa` como `ddmmyy` (ej. `011226.xlsx` de `~Karito💗`).
3. Apenas un grupo esté comprobado, escribe una línea en `cierre_01-12\LISTOS.txt` (`GRUPO | ruta del .txt | ruta del xlsx de Sibie | n.º fotos`). Otra ventana arma la caja con eso: no esperes a tener todos.
4. Orden: los que Sibie ya mandó primero. No exportes los grupos donde hoy solo está el aviso de cierre (≈27-28 mensajes no leídos y ningún pedido).
5. Si Dota 2 (dota2.exe) está abierto, pausa.
6. Final: tabla en `ENCARGOS\RESULTADO_cierre_0112_chats.md` (grupo, zip íntegro, fotos/PDF, ¿tiene Excel de Sibie?, hora) y una línea en `RETOMAR.md`.
