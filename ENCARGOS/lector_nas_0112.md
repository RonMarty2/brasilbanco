# Encargo · Lector WhatsApp: terminarlo y llevarlo al NAS · 01-12 22:45 (copiloto, Ronald: «¿no debería hacerse de una vez lo del NAS con una cuenta agy?»)

ZONA: `RONALD\_lector_wa\`, `C:\Users\lmigu\brasil_fotos_local\wa_vivo\`, el NAS. NO TOCAR: `llenar_caixa.py`, `brasil_fotos_local\cierre_01-12\` (otra ventana termina las cajas del 01-12), el celular por adb, el Chrome de Ronald. WhatsApp: SOLO LEER, nunca escribir ni enviar.
Agentes: `caixa-diaria` (brasilbanco\.claude\skills\caixa-diaria\SKILL.md), `ejecutor-agy`.
Antes de empezar lee: `relevos\4a43f1fc.md` (_AGENTES_CENTRAL; ACTUALIZACION 22:25 = causas raíz ya halladas, NO repetir el diagnóstico) y `ENCARGOS\lector_whatsapp_pc_0112.md` §LISTA COMPLETA Y PRUEBA DE ACEPTACIÓN y §8.

## Paso 1 · Mirar el NAS (solo mirar, 10 min)
Synology DS218+, Tailscale 100.112.204.87, llave `~/.ssh/id_ed25519_nas` (usuario SSH: buscarlo en `~/.ssh/config`, `herramientas\nas_*.py` o `CONFIG.json`; si no aparece, preguntar en 1 línea). Medir: RAM total/libre, CPU, disco libre, versión de Docker (ya corre jellyfin). Anotar en RESULTADO. Si la RAM libre < 600 MB o no hay Docker: parar el paso 3 y decirlo.

## Paso 2 · Arreglar el lector (en la PC)
Parche de `lector_wa.py` con los 5 arreglos del relevo (filas vacías, blob de mayor área, PDF/xlsx por la tarjeta, abrir grupos con el buscador, reacciones/citas/reenviados) + puntos 1-7 de la LISTA COMPLETA (día entero desde la noche anterior). Luego PRUEBA DE ACEPTACIÓN: grupo por grupo de los 17 de `cierre_01-12` con `chat\`, lector → `exportar_dia.py` → `llenar_caixa.py` en una COPIA → mismos pedidos y mismo F65 que el chat exportado. Tabla grupo | pedidos lector/exportado | F65 lector/exportado | igual.

## Paso 3 · Llevarlo al NAS (solo si el paso 2 pasa y el paso 1 dio RAM suficiente)
Contenedor Docker con Python + Playwright Chromium headless, perfil y `wa_vivo` en un volumen del NAS; `--vigilar 5` de 06:00 al cierre. El QR se escanea otra vez: dejar el QR como imagen en `wa_vivo\QR_NAS.png` (y avisar en RESULTADO «LISTO PARA QR»); NO esperar más de 15 min. Una vez vinculado, la tarea de la PC del §8 NO se instala (el NAS la reemplaza). Respaldo antes de cambiar cualquier archivo existente del NAS.

## Entrega
`ENCARGOS\RESULTADO_lector_nas_0112.md`: paso 1 (cifras), tabla del paso 2, estado del paso 3, qué falta. Anotar al terminar CADA paso (no al final).
