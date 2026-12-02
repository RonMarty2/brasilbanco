# Revisión independiente 7 · cajas a ciegas 01.12.2026 (claude, revisor)

Método: cada `nuestra\CAIXA_<GRUPO>_01.12.2026_CIEGAS.xlsx` y cada Excel de Sibie se copió al scratch y se recalculó con LibreOffice headless (perfil propio) antes de leer valores. Se comparó la lista de ENVIAMOS (Bs) contra ENVIADOS/ENVIAMOS de Sibie como multiconjunto, y ENVIOU (R$) contra REALES/ENVIOU, bloque por bloque. Nada se envió ni se editó fuera de este archivo.

Nota de signo: el Excel de Sibie de ADRIANO/ORION/RICHARD es la hoja tipo 1 (REALES / taxa / ENVIADOS) y su DIFERENCIA (M14) = ENVIADOS − REALES×taxa, sin saldo de ayer. Nuestra F59 es lo mismo con signo contrario; F65 = F59 + F62 (SD ontem).

| grupo | pedidos nuestro/Sibie | F65 nuestro | F65 Sibie | dif | causa |
|---|---|---|---|---|---|
| ADRIANO | 1/1 | 0,00 | 0,00 (M14 = 0) | 0 | Igual: 8520 Bs a 2,13 por 4000 R$. |
| FERNANDA | 0/0 | 0,00 | sin Excel; chat: solo «✅» de Helio | 0 | Sin operaciones el 01-12 (el chat solo tiene taxas y el cierre). |
| MARCE | 0/0 | 0,00 | sin Excel; chat sin pedidos | 0 | Sin operaciones; el «Posso mandar um valor??» de 21:35 es después del cierre, no es pedido. |
| ORION | 5/5 | 703,47 | 703,47 (chat Helio 21:43: «1854,47−1.151,00=703,47 devemos»; M14 = 1151) | 0 | Igual al centavo: 4 pedidos a 2,13 + 1 a 2,12, ENVIOU 100+100, SD ontem 1854,47. |
| RAFAELLY | 0/0 | 0,00 | sin Excel; chat: solo «✅» de Helio | 0 | Sin operaciones el 01-12. |
| RICHARD | 5/5 | 0,00 | 0,00 (M14 = 0) | 0 | Igual: 4 a 2,13 (1608 R$) + 1 a 2,12 (500 R$), cada fila idéntica. |
| KARINA | ?/78 | — | 1.219,62 (G65 recalculado = chat 21:17 «Debemos 1.219,62») | — | PENDIENTE: a las ~23:00 la caja nuestra aún no existía (agy seguía con el OCR de 38 MB de fotos). |

## KARINA: referencia de Sibie lista para comparar
Hoja CAIXA corrida una columna (taxa en B1, ENVIOU en C, ENVIAMOS en E, saldo en G59/G62/G65). Recalculada: 3 bloques, 2,13 (42 ENVIOU = 38.179 R$ / 41 ENVIAMOS = 79.300,67 Bs), 2,13 (32 / 32: 19.675,9 / 39.500,5), 2,12 (4 / 5: 2.350 / 8.669,93). 78 pedidos, F59 741,84, SD ontem 477,78, F65 1.219,62. Un ENVIOU sin pedido (C44 = 770 R$). Comparador listo: `python kar.py <scratch>` en el scratch del revisor (lee nuestra con offset 0 y Sibie con offset 1, y compara ENVIAMOS/ENVIOU como multiconjunto y por bloque).
