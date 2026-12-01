# Plan: programa del negocio, de principio a fin (01-12-2026)

**La idea:** una página donde ves cada cliente, su chat, sus pagos Pix y su caja del día, y la caja se llena sola. Tú revisas y apruebas. **Nada se construye todavía.**

## Dónde estamos hoy
- Helio, 21.10 (66 pedidos) y 12.09: la caja del programa dio **el saldo exacto** (21.10: 662,56). Para lograrlo se le dieron la tasa de la mañana y el saldo de ayer, copiados de tu caja real.
- Karina, 7 días: encontró 463 de 474 pedidos (98 %), pero sin saldo final porque su chat no trae las fotos.
- Otros días de Helio (02.09, 03.09, 11.09) todavía **no cuadran**.

## Pantallas, en el orden en que se construyen

| Paso | Pantalla y qué hace | Ejemplo de tu día | Qué falta |
|---|---|---|---|
| 1 | **Comparar:** subes el chat y tu caja; marca las diferencias. | Cierras a mano como siempre; después ves: «el 31.08 tienes pedidos que no están en el chat: 4410, 25, 100». | Chat de cada día exportado **con fotos**. |
| 2 | **Revisar caja:** la caja llena sola; lo dudoso sale «POR CONFIRMAR» junto a su foto. | Escribes la tasa de la mañana y el saldo de ayer, corriges un Pix mal leído y apruebas. | Leer mejor las fotos; decidir qué hacer con pedidos repetidos, rechazados o que no están en el chat. |
| 3 | **Hoy y Ficha del cliente:** quién está listo, a quién le faltan datos, su chat, sus Pix y sus saldos. | A las ~20:30, tras el aviso de «Gamora», ves: «Helio listo, Karina sin fotos». | Chats con fotos de Karina y Daniel Chagas (Daniel pone los montos solo en fotos). |
| 4 | **Hoja por cliente** (reales / tasa / enviados), el tipo de planilla más común. | Eliges Marcos Meza y el día; la hoja sale armada. | Probada solo en 2 hojas (11 de 11 pagos con 1 sobrante; 7 de 7). Probar más días. |
| 5 | **Página en internet** con clave, para ti y el equipo. | Entras desde el celular y ves el cierre. | Que lo anterior cuadre; decidir quién entra y dónde se guarda; tu permiso. |

Los pagos en bolivianos (comprobantes del banco) se agregan después del paso 4: ya se sabe de dónde salen, pero no están automatizados.

## Cuándo se puede confiar
Mientras tanto el programa **solo compara**. Propuesta: reemplaza tu caja de un cliente recién cuando dé el mismo saldo **5 días seguidos**.

## Lo que necesito de ti cada día de prueba
El chat del cliente exportado **con archivos**, con **todas las fotos ya descargadas** en el celular antes de exportar (las no descargadas salen «omitidas» y ese día no se puede armar), y tu caja hecha a mano.

## Riesgos
- **Dinero real:** un dato mal leído hace pagar de más o de menos. Nada se manda a clientes ni al grupo sin que tú lo apruebes; al inicio lo mandas tú.
- **No inventar:** lo que no está claro queda «POR CONFIRMAR».
- **Mensajes borrados o fotos que faltan:** quedan huecos que se llenan a mano.
- **Datos de clientes:** se quedan en tu computadora; nada va a internet sin tu OK.
- **Límites:** WhatsApp solo se lee; el programa no entra a los bancos.

## Pregunta para Ronald
¿Por dónde empezamos?
- **A (recomendada):** la pantalla **Comparar**, en tu computadora, solo con Helio. Sirve desde el primer día, no arriesga dinero y muestra qué falta corregir.
- **B:** primero la **página completa** con todas las pantallas y corregir la caja después. Se ve más pronto, pero mostraría saldos que todavía pueden estar mal.

## Meta ampliada (Ronald, 01-12 ~11:45)
«todo lo que estamos aprendiendo sirve para mejorar nuestro saas, automatizar, tener una versión software o app para los diferentes empleados o el jefe… planifiquemos, obviamente solo cuando tengamos todo claro».
- Lo aprendido (EL_NEGOCIO_EXPLICADO.md, SABEMOS_HACER.md, COMO_SE_LLENA.md) es la base del programa: cada «A MEDIAS/NO» que pasa a «SÍ» es una pantalla que se puede automatizar.
- El programa final tendrá una vista por PUESTO (jefe, PAGAMENTOS, quien anota los Pix, quien cierra cajas = Ronald…), no una sola para todos.
- **«Todo claro» = estas 4 cosas, y recién ahí se hace el plan grande:**
  1. Cada puesto de la empresa: quién es, qué hace, en qué Excel o grupo (hoy no se sabe quién arma Bass, extracto y abiertos).
  2. Los 6 tipos de Excel en «SÍ» o con la regla escrita (SABEMOS_HACER.md).
  3. La CAIXA de Ronald cuadra con el programa varios días seguidos (pantalla Comparar).
  4. Las «por confirmar» de EL_NEGOCIO_EXPLICADO.md respondidas.
- Mientras tanto NO se diseña la app completa; se sigue aprendiendo y se anota.
