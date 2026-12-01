# Retomar brasilbanco (01-12-2026, ventana d1 / a4f1ee05)

Detalle: `RONALD\COMO_SE_LLENA.md`, fila «01-12 (8)». El relevo 55f2355c ya está atendido.

## Hecho (no repetir)
- Comparar rápida (1-7 s) y lee las cajas hasta su fórmula de suma. Probado en 135 cajas (127 cuadran, antes 120).
- 02.09 y 03.09 de Helio: los 2 pagos nuevos están en la caja hecha a mano; no se restauró nada.
- Hojas por cliente: 13 de 18 (`RONALD\_analisis\probar_18_hojas.py`).
- Respuesta de la empresa (un grupo por cliente) anotada; SABEMOS_HACER y la skill caixa-diaria al día.
- Segunda lectura de agy revisada y registrada. Copiloto avisado.

## Falta
1. `llenar_caixa.py`: leer el precio de la mañana (2.ª línea del «Bom dia» de PAGAMENTOS) y probar sin `--taxa-ini real` (21.10 y 12.09 no deben dañarse).
2. Entender las diferencias que quedan: 03.09 (pedido 1000 y precios 2,40/2,405 cruzados), 02.09 (pocas líneas), 01.09 y 31.08.
3. De otras ventanas (no tocar desde aquí): etiqueta del Bass y `EL_NEGOCIO_EXPLICADO` (md y página).
- 01-12 ~14:00 · Ronald pidió cerrar todo y dejarlo listo para retomar con el copiloto (agy A y B sin cuota: A 14:45, B ~15:34). Ventanas cerradas. Estado y orden: _AGENTES_CENTRAL\relevos\retomar_brasilbanco_0112.md. Faltan: bajar YANAILDE/LIDIANE/KARINA, revisar y aplicar parche 20261201-132828_codigo, puntos 1-4-2-3-7 de LO_QUE_FALTA_APRENDER.
- 01-12 16:13 · Chats con fotos (6/6 listos en RONMARTY): bajados por USB, tamaño exacto + `testzip` OK (incluido LIDIANE y KARINA), extraídos `.txt` + 23/11–01/12 (405 adjuntos: 380 fotos, 15 PDF, 10 Excel) en `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos\`, anunciados en `ENCARGOS\CHATS_LISTOS.txt` y cerrados en `ENCARGOS\RESULTADO_chats.md`.
- 01-12 16:44 · Programa tarde cerrado (`ENCARGOS\RESULTADO_programa_tarde.md`): `llenar_cliente.py` (`bak_0112t`) con parche completo (`9/9` bordes, `88/88` tasas exactas, `13/18` iguales y `109/110` montos con 5/5 diferencias explicadas como datos/cortes del Bass); `llenar_caixa.py` (`bak_0112t`) normaliza `O→0` en IDs `E...` (`31.08` 84/84 Pix exactos; `03.09`/`12.09`/`21.10` en `0,00`; 4/4 `POR CONFIRMAR` sin saludo en chat); fila 3 de `LO_QUE_FALTA_APRENDER.md` actualizada.
