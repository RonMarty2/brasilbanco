# Encargo · LECTOR DE WHATSAPP EN LA PC (empresa) · 01-12-2026

## Lo que decidió Ronald (sus palabras)
«¿no podemos usar un script? abro el WhatsApp de la PC, conecto ahí el WhatsApp de la empresa y tú usas ese programa para revisar, organizar, guardar, etc.»
«exportar todo el chat, volver a analizar todo el chat para analizar el día de operaciones ES INEFICIENTE».

## Qué construir (carpeta nueva, única zona de esta ventana)
`C:\Users\lmigu\SynologyDrive\10.TRABAJO_LOCAL\brasilbanco\RONALD\_lector_wa\` (código) y datos en `C:\Users\lmigu\brasil_fotos_local\wa_vivo\`.

1. `lector_wa.py` (Python + Playwright, ya instalado): abre WhatsApp Web OFICIAL (web.whatsapp.com) en una ventana PROPIA con perfil persistente `C:\Users\lmigu\brasil_fotos_local\wa_perfil\` (NO el Chrome de Ronald, NO su perfil). La primera vez muestra el QR para que Ronald lo escanee con el celular de la empresa; después queda vinculado.
2. SOLO LEER: el programa nunca escribe, nunca envía, nunca marca nada a propósito, nunca borra. Sin clics en botones de enviar/responder/reaccionar. Ritmo humano (pausas de segundos entre chats, nada de ráfagas).
3. Incremental: por cada grupo guarda en `wa_vivo\<GRUPO>\mensajes.jsonl` (hora, autor, texto, tipo, id del mensaje) solo lo NUEVO desde la última lectura (recuerda el último id en `wa_vivo\estado.json`). Las imágenes y PDF de comprobantes se descargan a `wa_vivo\<GRUPO>\<dd-mm>\media\` con nombre `<hora>_<id>.<ext>`.
4. Modo `--una-vuelta` (recorre los grupos con mensajes nuevos y termina) y modo `--vigilar N` (repite cada N minutos). Avance visible en consola y log `wa_vivo\lector.log`; Ctrl+C lo corta limpio.
5. `exportar_dia.py <dd-mm> <GRUPO>`: arma desde `mensajes.jsonl` + media un `.txt` con el MISMO formato que el «Exportar chat» del celular (para que `RONALD\_analisis\llenar_caixa.py` lo lea sin cambios) solo con los mensajes de ese día (desde el cierre anterior «encerrando nossas operações» hasta el de hoy).

## Prueba (antes de decir «listo»)
- Sin QR escaneado: el programa abre la ventana, muestra el QR y espera sin error.
- Pruebas sin red: `exportar_dia.py` con un `mensajes.jsonl` de ejemplo armado del chat de LIDIANE de `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\LIDIANE\chat\` debe producir un .txt que `llenar_caixa.py` lea igual que el original (mismos pedidos 11/11).
- Escribe `ENCARGOS\RESULTADO_lector_whatsapp_pc_0112.md`: qué hace, cómo se corre (1 línea), qué se probó con evidencia, qué falta (el QR lo escanea Ronald).

## NO tocar
`llenar_caixa.py` y `cierre_01-12\` (los usa otra ventana), el celular por adb, el Chrome de Ronald, WhatsApp de Ronald. Nada se envía a nadie.
Agentes: caixa-diaria (`brasilbanco\.claude\skills\caixa-diaria\SKILL.md`), ejecutor-agy.

## AGREGADO 01-12 ~22:00 (Ronald: «lee lo que ya entregaron los que hacen el trabajo que yo debo hacer, esos serán para que comparemos lo que hace nuestro SaaS … lo de cerrar cajas»)
- El lector TAMBIÉN guarda las cajas que entregan las operadoras (Sibie/Helio, Karito: los `.xlsx` de cierre «<GRUPO> dd.mm.aaaa.xlsx» y sus mensajes de saldo) en `wa_vivo\<GRUPO>\<dd-mm>\operadora\`, aparte de `media\`.
- Esas cajas son SOLO LA REFERENCIA para comparar: nuestro programa arma su caja a ciegas con los mensajes y comprobantes, nunca copia ni lee cifras de la caja de la operadora. `exportar_dia.py` NO pone esos .xlsx en el .txt que lee llenar_caixa.py.

## DECISIÓN 01-12 ~22:10 (Ronald: «a»)
QR una sola vez en la ventana propia del lector (perfil aparte). NO se usa la pestaña de WhatsApp Web del Chrome de Ronald, ni de noche.

## AGREGADO 01-12 ~22:20 (Ronald: «¿basta con las imágenes nada más y qué hay de los stickers, marcas que se dejan etc etc?»)
Se guarda TODO lo que se ve: reacciones (emoji, quién, sobre qué id de mensaje), stickers, respuestas citadas (id del mensaje citado), editados, borrados, reenviados, audios, documentos, ubicaciones, mensajes de sistema. Campos nuevos en mensajes.jsonl: reacciones[], cita_id, editado, borrado, reenviado. Ninguna fila vacía ni con hora 00:00.

## LISTA COMPLETA Y PRUEBA DE ACEPTACIÓN · 01-12 ~22:30 (Ronald: «¿solo eso? … estás olvidando todo lo que necesitamos de cada chat»)
Sacada de caixa-diaria (SKILL.md) y de lo que lee llenar_caixa.py. El lector no está listo hasta cumplir TODO:
1. **El día ENTERO de cada grupo**, sin huecos: subir (scroll) hasta el «encerrando»/saldo de la noche anterior. La 1.ª vuelta guardó solo lo visible (14-55 mensajes por grupo).
2. **TODOS los grupos**: clientes (los 17 de cierre_01-12\LISTOS.txt y los demás) + PAGAMENTOS (saludo «Bom dia» con ❌taxa❌ y cambios de taxa) + grupos de Conferencia (Romer, Nicol: marcas «x» y «2») + el aviso del jefe «estamos cesando nuestras operaciones». La 1.ª vuelta no abrió 23 (LIDIANE, Yanailde, HELIO, JOSÉ ALBERTO…).
3. Cada mensaje con **hora y autor reales** (cliente, su encargado tipo «atendimento Brito», operadora, control). Ninguna fila vacía ni 00:00.
4. **Texto exacto** con emojis: taxas ❌2,34❌, ⚠️encerrando⚠️, ✅, pedidos en número y en palabras («Preciso de 100», «1000bs», «7.630»), «a x p = b», «Do saldo»/«Sumo», saldo de la noche («662,56 devemos»), marcas del control («Doble», «No es nuestro», «Qr vencido»).
5. **Comprobantes**: TODAS las fotos y PDF (Pix, vouchers BB, QR bolivianos) en su grupo y con su **pie de foto**; nada «omitido».
6. **Audios** (el jefe manda notas de voz), documentos, Excel de la operadora (aparte, solo referencia).
7. Reacciones (emoji, quién, sobre qué id), stickers, respuestas citadas (cita_id), editados, borrados («Se eliminó este mensaje»/«Esperando este mensaje» = hueco que se marca), reenviados, ubicaciones, mensajes de sistema.
**PRUEBA DE ACEPTACIÓN (la que manda):** para cada grupo de cierre_01-12 que tiene chat exportado del celular (`<GRUPO>\chat\`): `exportar_dia.py 01-12 <GRUPO>` → `llenar_caixa.py` debe dar los MISMOS pedidos y el MISMO F65 que con el chat exportado (y por tanto que Sibie en los 12/15 ya iguales). Además: nº de mensajes y nº de adjuntos del 01-12 lector vs exportado, grupo por grupo. Tabla en RESULTADO. Si algo del chat exportado no está en lo del lector, es un faltante del lector: se corrige, no se explica.

## 8. LEER DÍA A DÍA DESDE QUE EMPIEZA EL DÍA · 01-12 ~22:35 (Ronald: «¿no podemos hacer para que guarde día a día apenas empieza el día? así ya tenemos todo para la noche»)
Recién cuando pase la PRUEBA DE ACEPTACIÓN:
- Tarea programada de Windows que arranca sola cada día a las 06:00 con `lector_wa.py --vigilar 5` y se apaga sola después del cierre (cuando ya llegaron el aviso del jefe y los saldos de la noche, o a las 23:30 como tope).
- Sin ventanas negras (pythonw / CREATE_NO_WINDOW). La ventana de WhatsApp del lector, minimizada o fuera de la vista: Ronald no debe tener que tocarla.
- **Dota 2 primero:** con `dota2.exe` abierto, el lector se pausa (no abre grupos ni baja fotos) y sigue al cerrarse el juego; al volver, lee lo que llegó mientras tanto.
- Si WhatsApp pide de nuevo el QR (se desvinculó) o falla 3 vueltas seguidas: lo escribe en `wa_vivo\AVISO.txt` y en el log; no reintenta sin fin.
- Al cierre deja por grupo el día listo (`exportar_dia.py` ya corrido) para `llenar_caixa.py`.
- Prueba: forzar la tarea a una hora cercana y ver en el log que arrancó, leyó solo lo nuevo, se pausó con un `dota2.exe` falso (un .exe de prueba con ese nombre) y se apagó a la hora tope.
