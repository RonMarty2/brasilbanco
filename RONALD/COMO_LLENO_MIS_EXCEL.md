# Cómo lleno mis Excel cada noche (guía práctica para Ronald)
> **NC Vargas · 01-12-2026** · También disponible en Word (`COMO_LLENO_MIS_EXCEL.docx`, 2 páginas) con diagramas a color.
> Lo que todavía falta validar con la empresa dice **(por confirmar)**.

**4 palabras del negocio para ubicarte rápido:**
- **Real (R$) y Pix:** moneda de Brasil y transferencia instantánea (como nuestro QR). El cliente manda la foto del Pix en su grupo de WhatsApp.
- **Taxa (precio):** cuántos bolivianos vale 1 real hoy (ej. `2,34` → por R$ 1.000 se pagan 2.340 Bs). Cambia varias veces al día.
- **CAIXA / Hoja por cliente:** los dos modelos de Excel de cierre. Cada cliente tiene **su propio grupo de WhatsApp** y usa uno de estos dos modelos.
- **Bass:** archivo diario donde la oficina anota todos los Pix que entraron y les pone al lado el nombre del cliente (ej. `marcos m`).

---

## 1. CAIXA — la planilla que pide el jefe cada noche
**Plantilla vacía:** `RONALD\CAIXA EM BRANCO 2.xlsx` · **Cuándo empiezas:** tipo **20:30**, cuando José avisa en el chat desde «Gamora» *(por confirmar si Gamora y PAGAMENTOS 🚀 son el mismo número)*: `⚠️estamos encerrando nossas operações por hoje⚠️` («estamos cerrando por hoy»).

```
┌──────────────────────────┐  ┌──────────────────────────┐  ┌──────────────────────────┐
│ BLOQUE 1 (mañana)        │  │ BLOQUE 2 (1.er cambio)   │  │ BLOQUE 3, 4… (más cambios│
│ Precio: A1 (ej. 2,34)    │  │ Precio: G1 (ej. 2,345)   │  │ Precio: M1, S1, Y1…      │
│  B3..B45  │  D3..D45     │  │  H3..H48  │  J3..J48     │  │  N/P, T/V, Z/AB…         │
│  ENVIOU   │  ENVIAMOS    │  │  ENVIOU   │  ENVIAMOS    │  │  (ENVIOU = R$ del Pix)   │
│  (R$ Pix) │  (Bs pedido) │  │  (R$ Pix) │  (Bs pedido) │  │  (ENVIAMOS = Bs pedido)  │
│  B49 = SALDO bloque 1    │  │  H52 = SALDO bloque 2    │  │  N52, T52 = SALDO bloque │
└──────────────────────────┘  └──────────────────────────┘  └──────────────────────────┘
                                           │
                                           ▼
     ┌─────────────────────────────────────────────────────────────────────────┐
     │ RESUMEN ABAJO (se calcula solo, salvo F62):                             │
     │  F59  SALDO DEVEDOR HOJE  = suma de los saldos de hoy (B49+H52+N52+T52) │
     │  F62  SD ONTEM            = saldo de anoche (tú lo escribes a mano)     │
     │  F65  SALDO DEVEDOR TOTAL = F59 + F62  ← debe cuadrar con el chat       │
     └─────────────────────────────────────────────────────────────────────────┘
```

### Paso a paso (celdas reales)
1. **Pon el precio de la mañana en `A1`:** búscalo en la **2.ª línea** del mensaje `Bom dia amigos e clientes!` de **PAGAMENTOS 🚀** (viene entre ❌, ej. `❌2,34❌`). Si no hubo saludo esa mañana, confirma el precio antes de cerrar *(por confirmar la regla si falta saludo)*.
2. **Abre un bloque nuevo (`G1`, `M1`, `S1`, `Y1`…)** cada vez que **PAGAMENTOS 🚀** publique un precio distinto (`❌2,345❌`, `❌2,335❌`).
   - **Mismo precio = mismo bloque:** si más tarde vuelve un precio que ya usaste hoy, sigue anotando en ese mismo bloque.
   - **Pedidos después de «encerrando»:** van en un bloque aparte al final (ej. `S1`), aunque sea el mismo precio. Si un bloque supera 43 filas, sigue en el siguiente bloque con el mismo precio. *(Si una caja corta un bloque en otra hora: por confirmar por qué).*
3. **Anota cada operación del bloque** (desde la fila 3 hacia abajo):
   - **`ENVIOU` (`B`, `H`, `N`, `T`…):** el monto en **reales (R$)** de cada comprobante Pix que el cliente (o su encargado) mandó en ese tramo. No importa que queden en el mismo renglón exacto que el pedido; el saldo usa las sumas del bloque.
   - **`ENVIAMOS` (`D`, `J`, `P`, `V`…):** el monto en **bolivianos (Bs)** que el cliente pidió pagar (el número suelto en el chat, ej. `295.91`, o frases como `Preciso de 100`) y que PAGAMENTOS pagó respondiendo con fotos del QR.
   - **Qué NO se suma:** mensajes marcados `Doble` (repetido), `No es nuestro` (el Pix no llegó) ni el primer QR de un `Qr vencido` (solo se cuenta el que sí se pagó). Si dice `Do saldo`, se paga con su saldo a favor (no es un Pix nuevo).
   - *Nota:* algunos clientes grandes calculan sus pedidos a 0,01–0,02 menos que la taxa de la fila 1 (por eso cada bloque deja un pequeño saldo; *regla exacta por confirmar*).
4. **Copia `SD ONTEM` en `F62`:** escribe ahí el saldo de ayer (`F65` de la CAIXA de anoche o el «Saldo …» que quedó escrito en el chat anoche). *(Por confirmar quién lo llena siempre, ya que en varias cajas aparece vacío).*
5. **Revisa `F65` y mándala:** Excel suma los bloques en `F59` y suma `F59 + F62` en **`F65` (`SALDO DEVEDOR TOTAL`)**. Verifica que **`F65` coincida con el saldo del cierre en el chat** *(por confirmar si el saldo lo escribe el cliente o tú)*. Luego guarda como `CLIENTE dd.mm.aaaa.xlsx` y **mándala al grupo de WhatsApp de ese cliente** (el cliente confirma con ✅).

### Ejemplo real que cuadra exacto — `HELIO 21.10.2026.xlsx`
| Bloque (precio) | `ENVIOU` (R$ recibidos) | `ENVIAMOS` (Bs pagados) | Saldo del bloque (Bs) |
|---|---:|---:|---:|
| **`A1 = 2,34`** (mañana y tramos a 2,34) | 43 Pix = R$ 19.137,70 (`B46`) | 42 pedidos = 44.489,67 Bs (`D46`) | `B49` = **292,55** |
| **`G1 = 2,345`** (1.er cambio `❌2,345❌`) | 6 Pix = R$ 2.960,00 (`H49`) | 6 pedidos = 6.901,46 Bs (`J49`) | `H52` = **39,74** |
| **`M1 = 2,335`** (2.º cambio `❌2,335❌`) | 16 Pix = R$ 13.421,27 (`N49`) | 15 pedidos = 31.177,83 Bs (`P49`) | `N52` = **160,84** |
| **`S1 = 2,34`** (después de «encerrando») | 3 Pix = R$ 1.416,91 (`T49`) | 3 pedidos = 3.301,42 Bs (`V49`) | `T52` = **14,15** |
| **Resumen abajo** | **`F59` (hoy) = 507,27 Bs** | **`F62` (SD ONTEM) = 155,29 Bs** | **`F65` = 662,56 Bs** ✅ |

En el chat de Helio esa noche quedó escrito `662,56 devemos` → **cuadra al centavo**.

---

## 2. Hoja por cliente — formato en español (tipo `MARCOS MEZA`)
**Ejemplos reales:** `RONALD\MARCOS MEZA 27.11.2026.xlsx` y `RONALD\YANAILDE 28.11.2026.xlsx`.
A la izquierda van los precios, al medio los reales, a la derecha los bolivianos pagados, y la diferencia te dice si cerró.

```
  PRECIOS (B4..B11)       REALES (C..J, desde fila 4)           BOLIVIANOS PAGADOS (P)
  ┌──────────────┐       ┌─────┬─────┬─────┬─────────┐         ┌──────────────────────┐
  │ B4 = 2,15 ───┼──────►│Col C│     │     │         │         │ P4..P12 = cada pago  │
  │ B5 = 2,12 ───┼───────┼────►│Col D│     │         │         │ en Bs (comprobantes  │
  │ B6..B11 = 1  │       │(R$) │(R$) │ E..J│(sin uso)│         │ QR Simple en el chat)│
  └──────────────┘       └─────┴─────┴─────┴─────────┘         └──────────┬───────────┘
         │                                                                │
         ▼                                                                ▼
  B15..B22 = precio × suma col.                                N11 = TOTAL ENVIADOS
  A30      = TOTAL Bs que debemos                              M14 = N11 − A30  ◄── ¡SI DA 0, CERRÓ!
```

### Paso a paso (celdas reales)
1. **Precios en `B4..B11`:** anota la taxa del día (la publica PAGAMENTOS 🚀 en el grupo del cliente). Cada fila manda sobre una columna: **`B4` → col `C`**, **`B5` → col `D`**, …, **`B11` → col `J`**. Las filas que no uses **déjalas en `1`**. *(Si el precio cambió en el día, por confirmar la regla exacta de qué Pix entra en cada columna).*
2. **Reales en `C..J` (desde fila 4):** busca en el **Bass** del día (y en el extracto del Banco do Brasil) todos los Pix con la etiqueta del cliente y la fecha de la hoja, y cópialos en la columna de su precio.
   - **Ojo con nombres parecidos:** `marcos`, `marcos m`, `marcos d` y `marco d` son **clientes distintos**.
   - Si un Pix se copió al Bass del día siguiente, **se cuenta una sola vez**.
3. **Bolivianos enviados en `P4` hacia abajo:** anota cada pago en Bs que PAGAMENTOS 🚀 mandó en el grupo del cliente (comprobante **QR Simple** respondiendo al QR del cliente). **Saldo que se arrastra (COMPROBADO 01-12):** si el día anterior quedó una deuda, va en `P4` en **negativo**. En `YANAILDE 28.11` el `-222.555,5` es lo que el chat dice el 27-11 a las 22:26 («341.591,57-119.036,07=222.555,5 devemos»). Con eso `M14 = N11 − A30` da el saldo nuevo, y no un error: −203.975,5 − 90.960,63 = **−294.936,13**, la misma cifra que Helio escribió en el chat el 28-11 a las 23:42 («294.936,13 devemos»). Si es negativo, **debemos** nosotros; si es positivo, **nos deben**.
4. **Revisa `M14` (DIFERENCIA):** Excel calcula solo `A26` (total reales), `A30` (bolivianos que debemos), `N11` (total enviados) y **`M14 = N11 − A30`**. Si **`M14` es `0`** (o menos de 1 Bs por redondeo), **el día cerró cuadrado**. Si sobra o falta dinero, revisa antes de enviar.

### Ejemplo real — `MARCOS MEZA 27.11.2026.xlsx`
| Qué se anotó | Celdas usadas | Cálculo automático de Excel |
|---|---|---|
| **Precio 1 (`2,15`) + 10 Pix** | `B4 = 2,15` · `C4:C13` = R$ 13.738,07 | `B15 = 2,15 × 13.738,07` = **29.536,85 Bs** |
| **Precio 2 (`2,12`) + 1 Pix** | `B5 = 2,12` · `D4` = R$ 200,00 | `B16 = 2,12 × 200` = **424,00 Bs** |
| **Total reales y debido** | `B6:B11 = 1` (sin uso) | `A26` = **R$ 13.938,07** · `A30` = **29.960,85 Bs** |
| **9 pagos en bolivianos** | `P4:P12` (11.825; 8.874,55; 430; …; 424) | `N11` (TOTAL ENVIADOS) = **29.960,84 Bs** |
| **Cierre final** | **`M14 = N11 − A30`** | **`−0,01 Bs` → CERRÓ EXACTO** ✅ |

---

## 3. Cómo te ayuda el programa hoy (3 líneas)
1. **Qué llena solo:** en la **CAIXA** lee del chat los pedidos (`ENVIAMOS`), los comprobantes Pix (`ENVIOU`) y el precio de la mañana (`A1`, cuando hubo «Bom dia»); en la **hoja por cliente** saca solos los reales (`C..J`) desde el Bass y el Banco do Brasil.
2. **Qué revisas tú siempre:** el **saldo final** (`F65` o `M14`), el **saldo de ayer** (`F62`), fotos que no se hayan descargado o se lean mal, y todo lo que salga marcado **`POR CONFIRMAR`** (cambios de precio o pedidos ajustados a mano).
3. **Cómo usarlo hoy:** tú llenas y mandas tu Excel a mano como pide el jefe; después pasas la CAIXA por **`SAAS\COMPARAR.bat`** (probado en Helio) solo para verificar si se te escapó algún pedido o Pix.

---

## 4. Lista de chequeo de 6 pasos para la noche
- [ ] **1. Espera el cierre (~20:30):** confirma el aviso `⚠️estamos encerrando…⚠️` en el grupo del cliente antes de cerrar.
- [ ] **2. Verifica los precios del día:** revisa el «Bom dia» (`A1` / `B4`) y cada cambio `❌precio❌` en orden de hora.
- [ ] **3. Limpia los descartes:** asegúrate de NO haber sumado ningún `Doble`, `No es nuestro` ni QR repetido por `Qr vencido`.
- [ ] **4. Revisa el saldo de ayer:** copia `SD ONTEM` en `F62` (en CAIXA) y confirma que no falte ningún Pix copiado de ayer.
- [ ] **5. Comprueba el cierre:** en CAIXA verifica que **`F65`** coincida con el saldo de la noche; en hoja por cliente verifica que **`M14` ≈ 0** (o explica la diferencia).
- [ ] **6. Envía y confirma:** manda el Excel al **grupo del cliente**, revisa si el cliente responde con **✅** y pasa `SAAS\COMPARAR.bat` si quieres doble chequeo.
