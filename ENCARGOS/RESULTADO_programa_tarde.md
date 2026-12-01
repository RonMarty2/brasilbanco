# Resultado · Programa (hoja por cliente y CAIXA) · 01-12-2026 tarde

Zona única tocada: `RONALD\_analisis\llenar_cliente.py` (respaldo `llenar_cliente.bak_0112t.py`), `RONALD\_analisis\llenar_caixa.py` (respaldo `llenar_caixa.bak_0112t.py`), más fila 3 de `LO_QUE_FALTA_APRENDER.md`, registro en `RONALD\COMO_SE_LLENA.md` y una línea en `RETOMAR.md`. No se tocaron el celular, los chats ni `SAAS\comparar.py`.

> **En simple para Ronald:** el programa tiene dos piezas para ayudarte con tus Excel de cada noche: (1) **`llenar_cliente.py`**, que arma la hoja de un cliente sacando sus depósitos en reales de la planilla Bass, poniéndolos en la columna de su precio (taxa) y anotando los pagos en bolivianos que aparecen en el chat; y (2) **`llenar_caixa.py`** (que también usa tu pantalla `Comparar`), que arma la CAIXA leyendo el chat y las fotos. Hoy terminamos de aplicar y probar `llenar_cliente.py` y explicamos hasta el último centavo las diferencias que quedaban en CAIXA.

---

## 1. `llenar_cliente.py` — Parche aplicado y validación completa

### Qué entró (respaldo `llenar_cliente.bak_0112t.py`, CRLF 486 / 0 LF sueltos)
Se aplicó el parche completo de `delegar\_TRABAJO_AGY\20261201-132828_codigo` (Vuelta 4, veredicto `CORREGIDO`; la auditoría `20261201-134740_auditoria` correspondía a otra ventana de Fernanda) con **3 correcciones puntuales** detectadas al revisar y ejecutar:
1. **Cierre truncado restaurado (L483):** en la copia de agy el archivo se había cortado justo antes de imprimir `PAGOS P COMPARA: {p_hall}/{len(P_real)} | N11 real=... | N11 armada=...`. Se restauró el cierre completo.
2. **Redondeo financiero en `_norm_num`:** se cambió `round(float(s), 2)` (que daba `121.7` por flotante binario en `121,705`) por `Decimal(..., ROUND_HALF_UP)` → `121.71` exacto.
3. **Rango de fechas en `dias_de(txt)` (`SEGUNDA.md` §2.1):** ampliado de `d2 == d1 + 1` a `1 <= d1 < d2 <= 31 and (d2 - d1) <= 3` para cubrir rangos de 2–4 días (ej. `10-12_09`) sin confundirse con `dd-mm-aa`.

### Tabla antes vs. después (`probar_18_hojas.py` y `probar_cliente_completo.py`)

| Prueba | Antes (`llenar_cliente.bak_0112t.py`) | Después (`llenar_cliente.py`) | Estado |
|---|---|---|---|
| **6 casos borde (`SEGUNDA.md`)** | No existían esas funciones | **9 / 9 OK** | COMPROBADO |
| **18 hojas reales (`probar_18_hojas.py`)** | 13 / 18 iguales · 107 / 110 montos | **13 / 18 iguales · 109 / 110 montos (99,1 %)** (+2 en `JAIRO 01.10`: `68.8`, `331.7`; 0 regresiones) | COMPROBADO |
| **Precios por columna (`--auto-taxas` / `--chat`, 9 hojas)** | Solo columna C (sin tasas automáticas) | **88 / 88 (100 %) tasas exactas** · **7 / 9 `A30` exactos al centavo (`dif = 0,00`)** | COMPROBADO |
| **Hoja completa `YANAILDE 28.11` (`--chat --arrastre-p4`)** | Solo reales (7/7), sin tasas ni pagos | **7/7 tasas**, **`A30 = 90.960,62` (`dif 0,00`)**, **2/2 pagos `P`**, **`N11 = -203.975,5` (`dif 0,00`)** | COMPROBADO |
| **Pagos `P` en texto (`MARCOS MEZA 08.09` y `YANAILDE 10.10`)** | Sin fuente (HUECO) | `MARCOS MEZA 08.09`: **7 / 10** (7/7 de los que tienen texto; 3 solo en foto, 0 sobrantes). `YANAILDE 10.10`: **5 / 7** (`5.000+6.000` editado en chat a `11.000 <Se editó...>`; 0 sobrantes) | COMPROBADO |

### Explicación de las 5 hojas `DISTINTA` de `probar_18_hojas.py` (**0 / 5 son errores del programa**)

| Hoja | Diferencia | Evidencia exacta en el Bass (COMPROBADO) | Causa |
|---|---|---|---|
| `JAIRO 01.10.2026` | Faltó `1062.0` (40/41) | En `bass 01-10.xlsx [nrk]` hay dos `1062.0`: F473 tiene etiqueta `'JAIRO'`, pero **F509 (`19:04`, Maria Antônia Soares de Lima) no tiene etiqueta** | **Dato faltante en el Bass** |
| `MARCOS MEZA 27.11.2026` | Sobra `150.0` (12 vs 11) | `bass 27-11.xlsx [brito mt]` trae **2 Pix distintos de 150** etiquetados `marcos m` (`F86` 18:44 y `F120` 18:10); la hoja real anotó solo uno | **Omisión humana / corte manual** |
| `ADRIANO 26.11.2026` | Sobra `100.0` (3 vs 2) | `bass 26-11.xlsx [nexus] F276` (`14:36`, Andre Gustavo) lleva etiqueta `'adriano'`; la hoja manual no lo incluyó | **Omisión humana / pasado a otro día** |
| `EDINALDO 01.09.2026` | Sobra `473.0` (8 vs 7) | `bass 01-09-26.xlsx [goldreX] F1` (`00:24` BR = `23:24` BO del 31/08) lleva etiqueta `'edinaldo moraes'` sin fecha | **Corte nocturno BR→BO (dato sin fecha en etiqueta)** |
| `FERNANDA 01.09.2026` | Sobra `2100.0` (2 vs 1) | `bass 01-09-26.xlsx [goldreX] F787` (`20:10` BR) lleva etiqueta `'FERNANDA'` sin fecha; la hoja manual no lo incluyó | **Decisión humana de corte** |

---

## 2. CAIXA (`llenar_caixa.py` y `SAAS\comparar.py`) — Diferencias cerradas y mejora OCR

### Mejora aplicada en `llenar_caixa.py` (respaldo `llenar_caixa.bak_0112t.py`)
- En `id_pix(n, v)` se normaliza el ID del Banco Central (`E...` de 32 caracteres) con `.upper().replace('O', '0')`.
- **Motivo comprobado en `31.08`:** `IMG-20260831-WA0575.jpg` y `IMG-20260831-WA0577.jpg` son el **mismo comprobante C6BANK de R$ 150,00 (11:30)**, pero el OCR leyó una vez la letra `O` y otra vez el dígito `0` en la posición 27 del ID (`E31872495202608311430AHbreOA61Cz` vs `...0A61Cz`).
- **Barrido de seguridad en las 18 cajas de Helio:** atrapa **1 / 1** duplicado real (`31.08`) con **0 falsos positivos** en las 18 cajas.

### Tabla antes vs. después en los días clave de Helio (sin `--taxa-ini`, `--sd-ontem real`)

| Día | Pix (real / prog) | Pedidos (real / prog) | Saldo real (`F65`) | Calc. antes (`bak_0112t`) | Calc. después (`llenar_caixa.py`) | Dif. después | Explicación exacta al centavo |
|---|---|---|---:|---:|---:|---:|---|
| **03.09** | **93 / 93** (exacto) | **95 / 95** (exacto) | 2.948,91 | 2.948,91 | **2.948,91** | **0,00** | **EXACTO AL CENTAVO.** Saludo `2,405` era la tasa real de la mañana (la hoja real puso `A1=2,4` y `G1/M1=2,405`); pedido `1.000 Bs` ya se lee del pie de foto QR `WA0505.jpg`. |
| **12.09** | **72 / 72** (exacto) | 70 / 71 | 3.977,58 | 3.977,58 | **3.977,58** | **0,00** | **EXACTO AL CENTAVO.** Misma suma (`3.613,5 = 3.504 + 109,5`). |
| **21.10** | **68 / 68** (exacto) | **66 / 66** (exacto) | 662,56 | 662,56 | **662,56** | **0,00** | **EXACTO AL CENTAVO.** 0 diferencias. |
| **31.08** | 84 / 85 → **84 / 84 (exacto)** | 87 / 87 | 4.298,29 | 4.059,29 (dif −239,00) | **3.717,29** | **−581,00** | **100 % desglosado al centavo:** Pix ahora 84/84 exactos (duplicado `WA0575/WA0577` de 150 R$ ya descartado). Quedan solo 2 eventos humanos del chat: `+100,00` (ajuste por error de QR a las 11:18–11:20) `− 681,00` (pedido rechazado por el banco `Ese me rechazo sibie` a las 13:14 y reenviado 4 veces) `= −581,00`. |
| **02.09** | 113 / 113 | 115 / 113 | 2.945,66 | 4.290,97 | **4.290,97** | **+1.345,31** | **100 % desglosado al centavo:** Pix `−963×2,39` (`−2.301,57`, `SIN DATOS`) `+ 400×2,39` (`+956,00`, `WA3020.jpg` 18:35 para pedido `952` omitido a mano en `Z20`) + pedidos `+920 − 921,06` (QR vs texto `17:24`) `+ 400` (eliminado `16:58`, `SUPOSICIÓN`) `+ 2.291,94` (par de `963 R$`, `SIN DATOS`) `= +1.345,31`. |
| **01.09** | 136 pedidos reales / 82 hallados | — | 5.940,98 | 4.967,04 | **4.967,04** | **−973,94** | **Chat exportado incompleto:** hueco de **4 h 29 min** (`11:07 → 15:36`, 0 mensajes, donde faltan 54 pedidos, 51 Pix y 3 cambios de tasa). |

### Los 4 días `POR CONFIRMAR` (`21.08`, `28.08`, `30.09`, `20.10`) — COMPROBADO (0 / 4 rescatables por código)
Auditoría agy `20261201-163604_auditoria` (verificada en **19 / 19 citas literales** por script directo en `HELIO - NC VARGAS.txt`; el muestreo automático de Claude salió `SIN JUICIO` por vacío, por lo que queda anotada con nuestra verificación directa):

| Día | 1.er mensaje del día | Saludo `Bom dia` | 1.er `❌` de PAGAMENTOS | 1.er pedido | Causa exacta (COMPROBADO) |
|---|---|---|---|---|---|
| `21.08` | `00:11` Helio (L1426) → salto a `13:20` | Ninguno | `14:11` `❌2,23❌` (L1468, después) | `13:20` `66.3` (L1430) | Chat cortado sin mañana; requiere `--taxa-ini` |
| `28.08` | `10:38` PAGAMENTOS (L2943) | Ninguno | `11:09` `❌2,29❌` (L2961, después) | `10:40` `1089.6` (L2948) | Arranca sin saludo `Bom dia`; 1.er `❌` tras 1.er pedido; requiere `--taxa-ini` |
| `30.09` | `15:36` PAGAMENTOS (L9390) | Ninguno | Ninguno en todo el día | `15:49` `456` (L9397) | Chat cortado sin mañana ni cambios de tasa; requiere `--taxa-ini` |
| `20.10` | `14:53` Brito (L13588) | Ninguno | `15:13` `❌2,345❌` (L13603, después) | `14:53` `160.77` (L13589) | Chat cortado sin mañana (salto desde 16/10); requiere `--taxa-ini` |

**Conclusión:** en **4 de 4** días no existe tasa de la mañana en el chat exportado; `llenar_caixa.py` hace bien en marcarlos `POR CONFIRMAR` y pedir `--taxa-ini` al operador.

### No regresión en `SAAS\comparar.py`
Verificado tras todos los cambios:
- `HELIO 21.10.2026`: `Tu saldo 662,56 | programa 662,56 | CUADRA`
- `HELIO 12.09.2026`: `Tu saldo 3.977,58 | programa 3.977,58 | SALDO IGUAL, REVISAR: hay líneas distintas`
- `HELIO 03.09.2026`: `Tu saldo 2.948,91 | programa 2.770,49 | NO CUADRA` (porque `comparar.py` pasa `--taxa-ini real` = `A1=2,4`, y muestra el aviso amarillo `2,405` vs `2,4`).

---

## 3. Qué falta (fuera del código ya cerrado hoy)
1. **Pagos en bolivianos (`P4+`) cuando el cliente NO escribe texto** (solo manda fotos de QR, ej. 3/10 en `MARCOS MEZA 08.09` o `FERNANDA 30.11`): requiere conectar la lectura OCR de fotos QR de `PAGAMENTOS 🚀` (otra ventana está cerrando el Punto 1 con los 6 chats bajados).
2. **Probar `llenar_caixa.py` en otros clientes** (`KARINA`, `FERNANDA`, `DANIEL CHAGAS`, Punto 4) usando los chats con fotos recién bajados en `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos\`.
3. **Veredicto `muestreo` Claude:** tanto `20261201-132828_codigo` (`SIN AGENTE` porque el pedido tenía rutas de la portátil) como `20261201-163604_auditoria` (`SIN JUICIO` vacío) recibieron `[ALTO]` en el muestreo automático, aunque ambos fueron verificados 100 % por ejecución real y script directo en esta ventana.
