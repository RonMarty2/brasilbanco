# ¿Qué Excel del negocio ya sabemos hacer? (01-12-2026)

**Respuesta corta:** ninguno del todo. De 6 tipos: **SÍ 0 · A MEDIAS 2 · NO 4.**
«SÍ» = sale completo e igual al hecho a mano, probado en varios días.

| Tipo | Qué es y cuántos hay | Quién lo hace | ¿Lo sabemos armar? | Qué falta |
|---|---|---|---|---|
| **Hoja por cliente y día** | Reales que mandó, tasa y bolivianos enviados. 514 + 4 de noviembre (carpeta `nov`) + 2 ejemplos | No se sabe | **A MEDIAS.** Solo los reales: **13 de 18 hojas iguales** (en 4 hubo que ajustar cómo se busca el nombre mirando la hoja real). Noviembre 4 de 6, con 24 de 24 montos; agosto-octubre 9 de 12, con 83 de 86 montos | Tasas y columna de cada Pix; bolivianos enviados; 4 hojas con un Pix de más y 1 con 3 de menos; anotaciones sin fecha |
| **CAIXA** | Caja en portugués por bloques de tasa. 135 | Ronald la hace desde el 01-12; antes, no se sabe | **A MEDIAS.** Helio: saldo igual en 21.10 y 12.09 (dándole la tasa de la mañana y el saldo de ayer); no en 31.08, 01.09, 02.09, 03.09 y 11.09 (en 12.09 el saldo es igual pero hay líneas distintas). Karina: 463 de 474 pedidos, sin saldo | Chats con fotos; leer mejor los Pix; que lea solo el precio de la mañana (ya sabemos dónde está en el chat) |
| **Variante vieja «cambio»** | Como la hoja por cliente, de agosto. 34 | No se sabe | **NO** (nunca probada) | Decidir si todavía se usa |
| **Bass** | Pix recibidos por día y cuenta, con el cliente anotado a mano. 33 de ago-oct (del WhatsApp) + 24 de noviembre (Drive) | Datos de la intermediaria (suposición); etiqueta a mano | **NO** | Cómo se obtiene la lista y con qué regla se anota el cliente |
| **Extracto Banco do Brasil** | Depósitos del banco, con «verif» o cliente a mano. Cerca de 31 + 1 en el Drive | Exportado del banco (suposición) | **NO** | Quién lo baja y cómo se anota |
| **Abiertos** (con «usados») | Depósitos aún sin cliente. Cerca de 58, incluidos 2 «ATUALIZADO», + 2 en el Drive | No se sabe | **NO** | Cuándo pasan de abiertos a un cliente |

## Lo que se miró ahora
- **Hojas de agosto a octubre:** repetidas el 01-12 con `_analisis/probar_18_hojas.py`. En un caso (Denis) es suposición que la anotación «denis zuñiga» sea ese cliente. También hay Bass con la fecha mal puesta en el nombre que el programa lee mal.
- **Los 35 «otro»:** 33 son Bass de agosto a octubre y 2 son abiertos «ATUALIZADO». No hay un tipo nuevo. Esos Bass no estaban anotados: permiten probar meses anteriores.
- **Banco y abiertos:** el reparto exacto difiere en 1 archivo (30/59 contra 31/58).
- **Quién los hace:** 540 de los archivos del WhatsApp dicen como autor «CARLOS» (puede ser solo quien creó la plantilla). Los del Drive no dicen nada.
- **Etiqueta de cada Pix (noviembre):** la mejor pista es quién paga: de 1.080 pagadores con 2 o más Pix, 811 (75 %) van siempre al mismo cliente (al azar sería 5 %). Esto es una pista, no la regla, y no se probó adivinando días futuros. La cuenta que recibe y los montos del chat no sirven.
- **No se pudo probar:** si la etiqueta sale del comprobante que llega al grupo (faltan los comprobantes de noviembre leídos).

## PREGUNTAR A LA EMPRESA
1. ¿Cómo sabes de qué cliente es cada Pix: por quién paga, porque el cliente avisa o de otra forma? **RESPONDIDA 01-12:** «Cada grupo es individual / Hay como 70 grupos / 70 nombres» (un grupo por cliente).
2. Si una persona paga para dos clientes, ¿cómo los separas?
3. ¿Qué significa «verif» y dónde se resuelve?
4. ¿«Abiertos» es la lista de Pix sin cliente? ¿Dónde y cuándo se asignan?
5. ¿De qué sistema salen los Bass y el extracto, y quién los llena? ¿Quién es «CARLOS»?
6. Si la tasa cambia en el día, ¿qué tasa le toca a cada Pix?
7. Adriano 26-11: hay un Pix de 100 anotado «adriano» que no está en su hoja. ¿Es un error?
8. Marcos Meza 27-11: sobra un Pix de 150. ¿A dónde fue?
9. ¿Se sigue usando la variante «cambio»?
