# Puestos de la empresa y cómo pasa un «abierto» a un cliente (01-12-2026)

> Medido con tres scripts y una revisión de chats sobre tus archivos reales (sin inventar nada):
> - [puestos.py](file:///C:/SynologyDrive/SynologyDrive/brasilbanco/RONALD/_analisis/puestos.py) sobre los **8 chats exportados** en `RONALD/_chats/` (del 16-08 al 30-11-2026). Se omitieron `MARCOS_MEZA.txt` y `YANAILDE.txt` del conteo principal porque eran capturas cortas de WhatsApp Web (luego se compararon aparte).
> - [abiertos.py](file:///C:/SynologyDrive/SynologyDrive/brasilbanco/RONALD/_analisis/abiertos.py) y [dudas_excel.py](file:///C:/SynologyDrive/SynologyDrive/brasilbanco/RONALD/_analisis/dudas_excel.py) sobre los **27 archivos de noviembre** en `RONALD/_drive_noviembre/` y los **807 Excel históricos** en `RONALD/_whatsapp_excel/`.
> - Revisión de contexto en los chats (`delegar/_TRABAJO_AGY/20261201-114329_auditoria`, verificada con búsqueda directa en los archivos).
> - Todo lo que dice **COMPROBADO** salió directo de los datos. Lo que dice **SUPOSICIÓN** es la lectura más probable, pero no consta explícitamente. Lo que dice **SIN DATOS** no está en ninguno de los archivos actuales.

---

## Parte 1 · ¿Quién hace qué en los grupos? (Puestos)

**Para ubicarte rápido:** cada cliente tiene su grupo de WhatsApp con la empresa (por ejemplo, `KARINA - NC VARGAS`). Si miramos quién escribe en **varios grupos distintos**, vemos a la gente de la empresa (los «puestos»): quién publica el precio, quién paga, quién revisa si el dinero llegó, y quién cierra las cajas de noche.

### Lo que encontró el script (COMPROBADO)

En los 8 chats revisados hay **9 cuentas que participan en más de un grupo** (además de los números propios de cada cliente):

| Autor en el chat | Grupos | Mensajes | Horario activo (mañana / tarde / noche) | Qué hace en el grupo | Ejemplos reales cortos |
|---|---|---|---|---|---|
| **PAGAMENTOS 🚀** | **8 de 8** | **16.977** | 00:07–23:31 (3.962 / 12.100 / 915) | **Operación en vivo todo el día:** abre la mañana con saludo (291 veces), publica y cambia el precio/taxa (1.273), envía **14.025 mensajes con archivos adjuntos/multimedia** *(**SUPOSICIÓN:** en su mayoría fotos de comprobantes de pago QR en bolivianos; el script cuenta adjuntos, no lee cada foto)*, avisa «Qr vencido» (47) y manda el aviso de cierre ~20:30 (269) | `Bom dia amigos e clientes!`, `❌2,21❌`, `Qr vencido`, `⚠️estamos encerrando nossas operações por hoje⚠️` |
| **Helio** *(en otros 7 grupos)* | **7 de 7** *(+ su grupo)* | **658** *(+1.244 en el suyo)* | 00:06–23:57 (**349** de noche 20–06 h en esos 7) | **Rol doble (COMPROBADO):** en `HELIO - NC VARGAS` pide y manda Pix como cliente/mesa; en **los otros 7 grupos** arma/corrige las planillas de clientes (`sibiejunior@gmail.com`, a quien `PAGAMENTOS 🚀` llama **`sibie`**), manda Excel cerrados (11 en Daniel Chagas, hasta 27-11), saldos nocturnos (74), `✅` de cierre (63), avisos de tasas y el 10-09 quitó miembros del grupo *(si además es socio/administrador: **SUPOSICIÓN**)* | `DANIEL 27.11.2026.xlsx`, `Devemos 110.547,15`, `✅️`, `Gracias sibie` |
| **+591 67281404** *(sin nombre guardado)* | **5 de 8** *(Daniel, Fernanda, José A., Karina, Lidiane)* | **230** | 00:11–23:41 (**214 de 230** de noche 20–06 h) | **Cierre nocturno (persona distinta de Helio, COMPROBADO):** envía planillas Excel (11 en Daniel Chagas), escribe saldos de cierre (42) y marca `✅` / `✅✅` (72) casi solo de noche; en varios días `Helio` corrige o confirma sus envíos; activo del 21-08 al **28-11** | `DANIEL CHAGAS 210826.xlsx`, `Debemos 1.159,90`, `✅✅`, `Ahorita reviso` |
| **Romer Conferencia Nc Vargas** | **8 de 8** | **53** | 09:59–21:16 (11 / 38 / 4) | **Control / verificación de Pix («conferencia»):** revisa en el sistema si el Pix realmente entró o está repetido; activo del 18-08 al **26-10** | `No es nuestro`, `Doble`, `No llego`, `Ya fue cobrado`, `ando esperando planilla brito mt` |
| **Nicol Conferencia** | **5 de 8** *(Helio, Karina, Lidiane, Marcos M., Yanailde)* | **27** | 10:31–23:42 (8 / 17 / 2) | **Control / verificación de Pix («conferencia»):** igual que Romer, revisa si el Pix llegó, ya se usó o está «en abierto» y pide nombre/hora del pago; activa del 20-08 al **26-10** | `Doble @PAGAMENTOS 🚀`, `Aun no llega`, `Ya pagamos`, `Este ya se uso`, `Otro grupo` |
| **Nielly** | **6 de 8** *(todos menos Helio y José A.)* | **179** | 10:34–21:37 (12 / 154 / 13) | **Cuentas en Brasil / soporte:** creó el grupo de Yanailde, pasa claves Pix nuevas cuando cambian, gestiona devoluciones («extorno») y bloqueos bancarios; del 20-08 al **27-10** (y el 30-11 añadió un número en Yanailde) | `esse dinero mande en ese pix`, `eu extorno`, `Te van manda los chicos el bloqueo` |
| **Victor** | **6 de 8** *(todos menos Helio y José A.)* | **91** | **10:30–19:12** (18 / 73 / **0** de noche) | **Cuentas en Brasil / soporte:** creó 4 de los 8 grupos, avisa cuando un Pix ya entró («Caiu»), autoriza a pagar a PAGAMENTOS y pasa CNPJ/Pix; activo del 17-08 al **11-09** | `Caiu`, `Pode pagar @PAGAMENTOS 🚀`, `Empresa NRK...` |
| **Carlos Vargas** | **5 de 8** *(Daniel, Helio, José A., Lidiane, Yanailde)* | **35** | 02:16–23:17 (3 / 8 / **24** de noche) | **Órdenes puntuales y saldos nocturnos** *(rol «jefe / supervisión»: **SUPOSICIÓN** por el apellido de la empresa y el tono de sus órdenes; los chats solo muestran mensajes de pago/devolución, saldos nocturnos y `✅`)*; activo del 22-08 al **27-10** | `Extorno amiga`, `Ya paga amiga`, `Debemos 146.406,55`, `✅` |
| **atendimento Brito** | **3 de 8** *(Helio, Marcos M., Yanailde)* | **8.763** | 00:40–23:44 | **Operador del grupo Helio** (8.754 msgs en Helio: 2.830 pedidos y 5.754 fotos). En Marcos Meza (4 msgs) y Yanailde (5 msgs) solo apareció el **21-08 y 27-08** de noche escribiendo el saldo | En Helio: `330`, `220`; en Marcos/Yanailde: `Devemos 3.330,05` |

### Aclaraciones importantes sobre los puestos

- **Sobre José / «Gamora» (COMPROBADO + SUPOSICIÓN):**
  - **COMPROBADO:** en los 8 chats exportados hay **0 menciones** a la palabra `gamora`. Todos los mensajes de cierre (`⚠️estamos encerrando nossas operações por hoje⚠️`) salen bajo el nombre **`PAGAMENTOS 🚀`** (269 veces). En los chats, el cliente Helio sí llama «José» a quien le atiende (`Gracias José`, `Puede pagar José`).
  - **SUPOSICIÓN:** el contacto que en otro teléfono o WhatsApp viste como «Gamora» es el mismo usuario/número de `PAGAMENTOS 🚀` (o un alias de José), o bien otro operador que manda el cierre desde ese mismo puesto.
- **Sobre quién escribía «Debemos / Devemos» y `✅` de noche (COMPROBADO):** antes creíamos que solo el cliente escribía el saldo nocturno. Los datos muestran que **Helio**, **`+591 67281404`** y **Carlos Vargas** también mandan Excel, `Debemos/Devemos` y `✅` de noche en varios grupos (el cliente también lo hace en grupos como Lidiane: 125 mensajes de saldo del número del cliente).
- **Por qué varios dejan de aparecer a fin de octubre (SUPOSICIÓN):** `Romer Conferencia`, `Nicol Conferencia` y `Carlos Vargas` no tienen mensajes en noviembre dentro de estos 8 chats (y `Victor` solo hasta el 11-09), mientras `+591 67281404` y `Helio` siguen hasta fin de noviembre. Puede ser cambio de número o que ahora revisan en otro grupo interno sin escribir en el chat del cliente.
- **Qué NO dicen los chats (hueco):** ninguno de estos chats muestra **quién llena en noviembre los `Bass dd-11`, el extracto del Banco do Brasil ni `abiertos noviembre`** en Google Sheets (lo que sí muestran las firmas internas de los Excel de agosto–octubre está en la **Parte 3, Duda 2**).

---

## Parte 2 · ¿Cómo pasa un «abierto» a un cliente?

**Para ubicarte rápido:** imagina que hoy entran 100 pagos Pix a las cuentas de la empresa en Brasil (por ejemplo, a través de `NRK`, `NEXUS`, `MT BRITO` o `ARVEN`). De 95 sabes de qué cliente son porque el cliente mandó la foto a su grupo, y al lado anotas su nombre (`smk`, `yanailde`). Los **5 que nadie reclamó hoy** se guardan en una lista aparte llamada **`abiertos`** («sin dueño todavía»).

Aquí medimos qué pasó en noviembre con esos pagos sin dueño en las dos listas de abiertos del Drive:

### 2.1. Lista de Pix de intermediarias (`abiertos noviembre.xlsx`) — COMPROBADO

- **Total de filas:** **257** filas en 5 columnas de cuentas (`NRK` 91, `MT BRITO` 77, `NEXUS` 67, `ARVEN` 19, `BASS` 1, más **2 filas anómalas** sin nombre o con una fecha en lugar del monto → **255 Pix válidos**).
- **¿Tienen marcas de estado ahí mismo?** **0 de 257.** Ese archivo no tiene columna de etiqueta, «usado» ni «verif».
- **¿Aparecen en los `Bass dd-11`?** **255 de 255** están en la planilla `Bass` de su día (mismo pagador, mismo monto y misma fecha del Pix).
- **¿Cuántos terminan con etiqueta de cliente en un `Bass`?** **32 de 255 (12,5 %)**:
  - **26 de 255** aparecen **días después** en un `Bass` posterior (casi siempre copiados al **bloque de la derecha** de un día nuevo, con la fecha del día nuevo en la etiqueta). Ejemplo real: un Pix de R$ 2.900 del **04-11** en `MT BRITO` estaba sin dueño, y el **12-11** aparece en el bloque derecho de `bass 12-11` con etiqueta **`yanailde 11-12`**.
  - **6 de 255** ya tienen etiqueta de cliente en el `Bass` de su **mismo día** (o se etiquetaron allí después de copiarlos a `abiertos`, o faltó borrarlos de `abiertos`).
- **¿Cuántos días tardan en recibir etiqueta de cliente (sobre esos 32)?**
  - Mínimo **0 días**, máximo **8 días**, mediana **2 días**.
  - Distribución exacta: **0 días:** 6 · **1 día:** 2 · **2 días:** 17 · **3 días:** 5 · **4 días:** 1 · **8 días:** 1.
- **¿Qué etiquetas de cliente recibieron esos 32?** Solo 6 clientes: **`marco d`** (11), **`yanailde`** (9), **`smk`** (4), **`arthur d`** (4), **`samuel`** (2) y **`helio`** (2).
- **¿Qué pasó con los otros 223 de 255?**
  - **5 de 255** pasaron en el bloque derecho de `Bass 30-11.xlsx` con la etiqueta **`verif 30-11`** (todos de `NEXUS` del 28-11).
  - **2 de 255** recibieron etiqueta interna (`nc vargaa` —errata de `nc vargas`— y 1 interna en NRK).
  - **216 de 255 (84,7 %)** aparecen en su `Bass` original **sin ninguna etiqueta** *(**aclaración:** esto NO prueba que sigan pendientes de cobro; solo muestra que en los `Bass` de noviembre no tienen texto en la columna de etiqueta, pues podrían haberse resuelto por fuera o después del 30-11)*.

*(Nota técnica descubierta al medir: Excel invirtió día y mes en fechas de noviembre como `03/11` → `11/03`, y `abiertos.py` ya lo corrige para no medir días falsos.)*

### 2.2. Lista del Banco do Brasil (`abierto banco de brasil noviembre.xlsx`) — COMPROBADO

- **Total de filas:** **62** depósitos de ingreso en efectivo/transferencia (**60** únicos; 2 filas están repetidas dentro del propio archivo). Tampoco tiene columna de etiquetas ni estado.
- **Cruce con el extracto completo (`banco de brasil noviembre.xlsx`):** **62 de 62** están ahí:
  - **8 de 62** ya tienen etiqueta de cliente **`arthur d`** (`arthur d 16-11` ×7 y `arthur d` ×1, todos del 16-11).
  - **8 de 62** (depósitos del 13-11) tienen etiqueta **`verif 24-11`**.
  - **46 de 62** aparecen **sin etiqueta** en el extracto completo *(misma aclaración: sin etiqueta en el Excel no garantiza que sigan pendientes)*.

### ¿Qué significa esto en la práctica? (COMPROBADO + SUPOSICIÓN)

- **COMPROBADO:** en los chats (`LIDIANE`, 26-10), el propio `Helio` explica qué es «en abierto»: *«Se não tinham sido cobrados / Todos estavam sem cobrar amiga»* (pagos que entraron a las cuentas de Brasil pero nadie había reclamado ni asignado todavía). En los archivos de noviembre, cuando un pago que estaba en `abiertos` aparece luego con dueño (32 de 255), **17 de 32 reciben etiqueta a los 2 días** (mediana **2 días**, rango de **0 a 8 días**), casi siempre copiados al bloque derecho del `Bass` del día nuevo con etiqueta `<cliente> <fecha>`.
- **SUPOSICIÓN:** en la operación diaria los abiertos viejos sí se van limpiando en algunas versiones (como se ve en ago–oct), pero en `abiertos noviembre.xlsx` quedaron 32 ya etiquetados (23 de ellos de la última semana, 21–28 nov) porque aún no se habían depurado o porque no siempre se borran al copiarlos al `Bass` del día.

---

## Parte 3 · Qué logramos responder con los archivos sobre las 5 dudas (01-12)

En lugar de preguntar de inmediato a la empresa, revisamos los chats, la firma interna («metadatos», es decir, el nombre o correo que guarda la computadora que editó un Excel), las series históricas de `abiertos` de agosto a octubre y todas las filas marcadas `verif` en noviembre:

### Duda 1 · ¿Quién es `+591 67281404` y quién manda desde «Gamora»?
- **COMPROBADO:**
  - `+591 67281404` es **otra persona distinta de `Helio`** y su perfil de WhatsApp es **`~Karito💗`**: en `DANIEL CHAGAS` el 2/9 a las 20:47, tras borrar `+591 67281404` dos mensajes, `PAGAMENTOS 🚀` escribe `Esta errado ese` y lo menciona como `@⁨~Karito💗⁩`, y 1 minuto después `+591 67281404` contesta `Ahorita reviso` (luego `Helio` sube `DANIEL CHAGAS 02.09.2026.xlsx` y marca `✅✅`). Escribe **100 % en español** (43 de 43 palabras inequívocas, 0 en portugués, vs `Helio` en portugués) y sus **11 de 11 Excel** (`ddmmyy.xlsx`) no tienen `core.xml` (hechos en Google Sheets/celular, mientras 8 de 10 de `Helio` salen de Excel con `sibiejunior@gmail.com`).
  - **«Gamora» = `José` = `PAGAMENTOS 🚀`:** en el audio del jefe (01-12-2026 07:29) se confirma textualmente que *«el José está utilizando un número que dice «Gamora»… donde empieza a mandar «estamos cesando nuestras operaciones por hoy día»»*. En los 8 chats exportados, **269 de 275** mensajes de `⚠️estamos encerrando nossas operações por hoje⚠️` salen bajo **`PAGAMENTOS 🚀`** (los otros 6 los reenvió `Helio`), hay **0** menciones a `gamora`, y **17 de 23** menciones a `José`/`Jose` tienen a `PAGAMENTOS 🚀` justo antes o después (≤5 min).
- **SIN DATOS:** el nombre completo / apellido de `~Karito💗` (`+591 67281404`).

### Duda 2 · ¿Quién arma y etiqueta `Bass`, el extracto del Banco do Brasil y `abiertos`?
- **COMPROBADO (parcial):**
  - Los **27 Excel de noviembre** del Drive (`_drive_noviembre/`) **no guardan autor interno** (`27 de 27` sin `docProps/core.xml`, que es lo que pasa cuando un archivo se descarga desde **Google Sheets**, la hoja de cálculo en la nube de Google Drive).
  - En los **Excel anteriores bajados del WhatsApp** (`_whatsapp_excel/`, ago–oct) que sí guardaron firma de computadora, aparecen **dos equipos distintos**:
    1. **Planillas de clientes / cajas:** **586 archivos** (incluidos **4 de 4 en noviembre**) fueron modificados por **`sibiejunior@gmail.com`** (518 creados en una plantilla de `CARLOS`, 68 de `.`; otros 22 modificados por `10` y 12 por `Nielly de Brito`).
    2. **Planillas `Bass`, extractos del Banco do Brasil y `abiertos`:** modificados por **`pop`** y **`201805537@est.umss.edu`**; además, **21 archivos de `abiertos`** fueron creados por **`59176922332`** (número que no aparece en los 8 chats) y los extractos de Banco do Brasil salen de `Apache POI` (exportación del banco). En los chats, `Romer Conferencia` escribe `ando esperando planilla brito mt` (26-10) y `Nicol Conferencia` / `PAGAMENTOS 🚀` consultan qué hay «en abierto».
- **SIN DATOS:** qué persona actual corresponde a las computadoras `pop`, `201805537@est.umss.edu` y `59176922332`, y quién exactamente edita en Google Sheets en noviembre desde que `Romer` y `Nicol` dejan de escribir en estos 8 grupos a fin de octubre.

### Duda 3 · ¿Por qué `Helio` cierra cajas y pone `✅` en otros 7 grupos?
- **COMPROBADO:** `Helio` es la persona a quien `PAGAMENTOS 🚀` llama **`sibie`** (`Yanailde`, 1/10: `@Helio lo propio no logro ver el valor` → `Helio: 10000` → `PAGAMENTOS 🚀: Gracias sibie`, más 3 veces en `HELIO - NC VARGAS`), que coincide con **`sibiejunior@gmail.com`** en los metadatos de **586 Excel de clientes/cajas** (incluidos los 4 de noviembre). En los chats, `PAGAMENTOS 🚀` le pide armar planillas (`@Helio logras hacer planilla`, `LIDIANE` 26/8 y 2/9) y el propio `Helio` escribe que rehace y corrige planillas de los clientes (`Eu vou refazer os meses pra trás das planilhas`, `Yanailde` 12/10). Es decir: **Helio / Sibie es el armador y revisor de las planillas de clientes y saldos nocturnos**, además de operar su propio grupo `HELIO - NC VARGAS`.
- **SIN DATOS:** su vínculo formal con la empresa (si es socio, encargado o empleado).

### Duda 4 · Cuando un pago de `abiertos` aparece días después, ¿lo borran de `abiertos`?
- **COMPROBADO (parcial):**
  - En las versiones sucesivas de agosto, septiembre y octubre (`_whatsapp_excel`), **SÍ se quitaban registros** entre una versión y la siguiente: por ejemplo, `AGOSTO COMPROBANTES ABIERTOS BRASIL` pasa de 52 a 41 registros (**22 quitados**, 11 nuevos); `ABIERTOS SEPTIEMBRE (6)` → `(7)-1` pasa de 146 a 137 (**9 quitados**, 0 nuevos); `Abiertos Octubre (10)` → `(13)` quita 73 y suma 74. Todas las hojas llamadas `USADOS` en los 10 archivos de agosto estaban vacías (**0 filas**).
  - En `abiertos noviembre.xlsx` (255 Pix válidos, fechas del **01-11 al 28-11**), de los **32** que ya tienen cliente en un `Bass`, **23 de 32 (72 %)** son de la última semana (`21-11` al `28-11`; solo 6 son del `04–10` y 3 del `11–20`), mientras que los 216 sin etiqueta se reparten parejo todo el mes (`01–10`: 62 · `11–20`: 75 · `21–28`: 79).
- **SIN DATOS:** si esos 32 Pix de noviembre (y los 8 depósitos del 16-11 de `arthur d` en Banco do Brasil) quedaron en `abiertos` solo porque faltaba la limpieza de fin de mes o porque no siempre se borran.

### Duda 5 · ¿Qué hace la empresa con un pago marcado `verif <fecha>`?
- **COMPROBADO (parcial):**
  - En los 24 `Bass dd-11.xlsx` hay **367 filas** marcadas `verif` (incluida 1 errata `verid 17-11`), y en `banco de brasil noviembre.xlsx` hay **66 filas** `verif` (40 `verif`, 8 `verif 24-11`, 7 `verif 23-11`, 1 `verif 04-11`, 10 del 04/11).
  - **0 de 367** en `Bass` y **0 de 66** en Banco do Brasil pasan después a un nombre de cliente dentro de noviembre.
  - Se anota con la **misma mecánica de «par espejo» que un cliente**: por ejemplo, **`verif 24-11` (156 filas)** aparece **76 veces** en el bloque izquierdo de días anteriores (`Bass 07-11` a `23-11`) y **80 veces** copiado al bloque derecho de `bass 24-11.xlsx`. En total, de 277 `verif <DD-11>`, 141 llevan la fecha del mismo archivo (bloque derecho) y 136 la de un día posterior (bloque izquierdo).
  - Solo **25 de 367** aparecen en `abiertos noviembre.xlsx`. No existe ningún archivo de cliente llamado `verif`, aunque en **97 de 367** filas el mismo pagador aparece en otros días pagando a `marco` (69) o `arthur` (24).
- **SIN DATOS:** qué significa operativamente `verif <fecha>` en el cierre (si quiere decir «verificado/cobrado por fuera», «devuelto», o asignado a una mesa/cuenta interna sin escribir el nombre del cliente).

### Sobre Carlos Vargas (COMPROBADO en rol operativo; cargo legal formal = SIN DATOS)
- **COMPROBADO:** `creator='CARLOS'` figura en **548 de 807 Excel (67,9 %)** de `_whatsapp_excel` — **100 %** de tipo `cliente_caixa` (0 en `bass`, `bb` o `abiertos`), lo que muestra que creó la plantilla base sobre la que `sibiejunior@gmail.com` y el equipo arman las cajas. En los 8 chats (35 mensajes en 5 grupos, 22-08 a 27-10): corrige a `Helio` (`Yanailde` 23/10 02:16: `Cliente deve` → Helio responde `Anotei errado aqui mas anotei certo na planilha lá`), llama a `Helio` para incidencias (`Daniel Chagas` 9/10), habla del operador de pagos en 3.ª persona (`Yanailde` 29/8: `Amiga el que hace los pagos esta de aniversario`), da paso a pagos/extornos (`Ya paga amiga`, `Extorno amiga`, `Si amiga ya empieza a pagar` → `PAGAMENTOS 🚀` paga minutos después) y cierra cajas él mismo con `💰`, `.`, Excel y suma de saldo (`22/8`, `31/8`, `2/9`, `27/10`). Es el **encargado/dueño operativo** de la empresa (su cargo legal exacto queda `SIN DATOS`).

---

## PREGUNTAR A LA EMPRESA *(solo lo que quedó SIN DATOS — anotado para consultar todo junto más adelante)*

1. **Quién arma hoy en noviembre los `Bass`, `abiertos` y Banco do Brasil en Google Sheets:** ¿quiénes eran `pop`, `201805537@est.umss.edu` y `59176922332` en ago–oct, y quién etiqueta en noviembre?
2. **Nombre completo de `~Karito💗` (`+591 67281404`) y vínculo formal de Helio/Sibie y Carlos Vargas:** ya comprobamos qué hace cada uno (`Gamora = José = PAGAMENTOS 🚀`, `Helio = sibie`, `+591 67281404 = ~Karito💗`, `Carlos Vargas` = dueño/encargado operativo y creador de la plantilla de 548 Excel); solo falta, si hace falta para roles del sistema, confirmar los nombres/cargos formales.
3. **Limpieza de `abiertos noviembre`:** en ago–oct sí borraban filas; ¿en noviembre quedaron 32 ya etiquetados (23 de la última semana) y 8 de `arthur d` en Banco do Brasil porque aún faltaba limpiar o porque a veces no los borran?
4. **Significado operativo de `verif <fecha>`:** vimos 367 filas `verif` en `Bass` (156 solo el `24-11`) y 66 en Banco do Brasil, y **0** pasan luego a un cliente; ¿qué representa `verif` en su cierre?
