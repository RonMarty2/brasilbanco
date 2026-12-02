# Encargo: App 1 del programa — CIERRE DE CAJA de la noche (puesto de Ronald) + menú de los 5 puestos

Lee y sigue la receta `.claude/skills/caixa-diaria/SKILL.md` (cómo se arma la CAIXA). El plan completo está en `SAAS/PLAN.md` (secciones 2, 3 y 5: Etapa 1). Español neutro, trato de tú en toda pantalla.

## Qué construir (sobre la copia)
1. `backend/cierre.py` (nuevo): para un DÍA (dd/mm/aaaa) y una carpeta de chats exportados de WhatsApp (`RONALD/_chats/*.txt` o `.zip` con multimedia):
   - detecta los grupos CON MOVIMIENTO ese día (hubo pedido, Pix o pago QR; saludos solos no cuentan);
   - arma la CAIXA de cada uno REUSANDO `RONALD/_analisis/llenar_caixa.py` (llamarlo por subprocess o importar su lógica; NO reescribir sus reglas ni modificarlo);
   - saldo de ayer = último cierre del grupo en el chat (como ya hace llenar_caixa.py);
   - devuelve por grupo: total, saldo final, lista «POR CONFIRMAR» (monto, hora, motivo, nombre del archivo de foto si existe) y ruta del Excel generado;
   - si se le pasa la CAIXA real (Excel hecho a mano), compara y da la diferencia por bloque y total.
2. En `backend/main.py` agrega SOLO rutas nuevas bajo `/api/cierre/` (listar grupos del día, armar uno/todos, bajar Excel, comparar con real). No cambies las rutas existentes.
3. En `frontend_pwa/` una pantalla «Cierre de la noche»: elegir día → botón «Armar todas» → tabla por grupo (cliente, total, saldo, cuántas POR CONFIRMAR, semáforo verde si 0 dudas) → al tocar un grupo, ver sus dudas y bajar el Excel. Texto simple, sin palabras de programador.
4. Menú de inicio con los 5 puestos del plan (Jefe, Pagos/José, Anotar Pix, Extracto BB, Cierre). Solo «Cierre» funciona; los otros 4 muestran «En construcción» con una línea de qué hará (tomada del plan).
5. `backend/tests/test_cierre.py`: casos reales de la receta — HELIO 21.10 (diferencia 0,00 contra su real) y al menos KARINA o LIDIANE 30.11; más un día sin movimiento que dé 0 grupos.

## Rutas
- Trabajas sobre una COPIA de `backend` y `frontend_pwa`: la raíz del proyecto (donde están `RONALD/`) se toma de la variable de entorno `BRASILBANCO_RAIZ`; si no existe, la carpeta padre de `backend`. Úsala en cierre.py y en los tests. La terminal está bloqueada: los tests los corre el control al final.

## Reglas duras
- NO tocar `RONALD/_analisis/llenar_caixa.py`, ni datos de clientes, ni `.env`.
- Nada envía mensajes ni entra a bancos: solo arma y muestra.
- La salida de la prueba empieza con un RESUMEN de 60 líneas o menos («x de y grupos cuadran», fallos); el detalle a un archivo aparte.

## Entrega (RESPUESTA.md, máx. 60 líneas)
Archivos creados/cambiados, cómo se abre la pantalla (comando), resultado de los tests (x de y) y qué quedó sin hacer.
