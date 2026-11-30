---
name: llenador-planilla-cliente
description: "Llena la hoja de UN cliente de NC Vargas para UN día (tipo 1: REALES / taxa / ENVIADOS) desde el Drive «Planillas Noviembre» y el chat del cliente, y la compara con la real si existe. Usar al pedir «llena la hoja de <cliente> del <día>», «arma la planilla» o al probar la automatización."
argument-hint: "<CLIENTE> <dd.mm.aaaa>"
---
# llenador-planilla-cliente (brasilbanco · NC Vargas)
Creado 30-11-2026. Ronald: «no debe existir huecos ni dudas»; «exportar que??? debes hacerlo tú»; «cuidado revises todo de manera innecesaria, son muchos días».

## Antes de nada
1. Lee `RONALD/COMO_SE_LLENA.md` (≈70 líneas) y su tabla «Registro de lo ya hecho». Lo que ya está ahí NO se vuelve a investigar.
2. Solo LEER el WhatsApp de la empresa. Nunca escribir ni enviar. Abrir un grupo lo marca como leído en el celular de la empresa: grupo que no esté en el registro como ya leído → preguntar a Ronald antes (A/B) y avisarle cuál quedó leído.
3. Datos de clientes: `_whatsapp_excel/`, `_chats/`, `_pruebas/`, `_drive_noviembre/` no se suben a git.

## Pasos
1. **Etiqueta del cliente** (regex): mira `_analisis/etiquetas_noviembre.csv`. Ojo con nombres parecidos que son OTROS clientes: «marcos» ≠ «marcos m» ≠ «marcos d» ≠ «marco d».
2. **Reales (columnas C..J):** `python RONALD/_analisis/llenar_cliente.py "<CLIENTE>" dd.mm.aaaa "<regex>" [--taxa X] [--comparar "<hoja real>.xlsx"]` → `RONALD/_pruebas/<CLIENTE> <fecha> (armada).xlsx`.
   - Toma los Pix del Bass (y BB) con la etiqueta del cliente y la FECHA DE LA HOJA (la etiqueta lleva la fecha de la hoja, no la del Pix); sin fecha = Bass de ese mismo día.
   - Un Pix copiado al Bass del día siguiente cuenta UNA vez (ya lo hace el script).
3. **Taxa (B4..B11):** la escribe «PAGAMENTOS 🚀» en el grupo del cliente, solo el número. La hoja usa la PRIMERA del día. Si hubo varias en el día y no se sabe qué Pix va con cuál → la hoja sale con la primera y se marca **POR CONFIRMAR** (no adivinar). Filas sin uso = 1.
4. **Pagos en bolivianos (P4 hacia abajo):** salen de los comprobantes «QR Simple» (UniMóvil Plus, Banco Unión) que PAGAMENTOS publica en el grupo del cliente, cada uno respondiendo al QR de la cuenta boliviana que mandó el cliente (el cliente suele escribir antes el monto, ej. «13600»). Un monto por comprobante, en orden de hora. Hoy se leen por imagen (WhatsApp Web, solo lectura, grupo ya leído); si no se pudo ver el comprobante, HUECO, no inventar.
5. **Comparar:** si existe la hoja real (`RONALD/_whatsapp_excel/` o `RONALD/*.xlsx`), `--comparar`. Diga IGUAL o la lista de diferencias (monto, columna). Una diferencia ya conocida (ej. el 150 de «marcos m» 27-11) se nombra como tal, no se reinvestiga.

## Al terminar
- Anota UNA fila en «Registro de lo ya hecho» de `COMO_SE_LLENA.md` (fecha · cliente y día · resultado · comando para verificar).
- A Ronald, en simple: qué cuadró (x de y Pix, total R$), qué quedó como HUECO o POR CONFIRMAR, y dónde está el Excel armado.

## Lecciones
- 30-11: YANAILDE 28.11 salió IGUAL 7/7 (42.805 R$) solo tras contar una vez los Pix copiados entre días; MARCOS MEZA 27.11 11/11 + un 150 sobrante sin explicar.
- 30-11: WhatsApp Web trae historial solo desde el 28-11; lo viejo está incompleto. El celular (Xiaomi) no deja abrir chats por adb: no reintentar.
