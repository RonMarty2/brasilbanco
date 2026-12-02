# Encargo · PRUEBA DE FUEGO 01-12 · armar NUESTRA caja de cada grupo y comparar con Sibie (copiloto, 21:00)

Recetas: caixa-diaria (brasilbanco\.claude\skills\caixa-diaria\SKILL.md, leer ENTERA) y ejecutor-agy.
NADA se envía a ningún grupo. WhatsApp no se toca (otra ventana, «Banco · bajar chats del cierre 01-12», es dueña única del celular).

## Zona
- Lee: `C:\Users\lmigu\brasil_fotos_local\cierre_01-12\LISTOS.txt` (crece mientras la otra ventana baja grupos) y cada `<GRUPO>\chat\` y `<GRUPO>\sibie\`.
- Escribe: `<GRUPO>\nuestra\` (caja nuestra + zip del chat), `cierre_01-12\COMPARACION.md`, y SOLO si hace falta `RONALD\_analisis\llenar_caixa.py` (respaldo `llenar_caixa.bak_0112noche.py` ANTES de tocarlo).
- No tocas el programa de las apps (backend, delegar) ni `LO_QUE_FALTA_APRENDER.md`.

## Cómo
1. Por cada grupo de LISTOS.txt: zip del `chat\` a `nuestra\chat_<GRUPO>.zip` y
   `python RONALD\_analisis\llenar_caixa.py "<GRUPO>.txt" 01/12/2026 --chatpix <zip> --real "<xlsx de Sibie>"` (el nombre del .txt da el nombre del archivo de salida: usa el nombre del grupo). Copia la CAIXA a `<GRUPO>\nuestra\`.
2. Primer caso ya corrido (LIDIANE): pedidos reales 11, acertados 2; faltaron {6390:1, 10000:6, 2544:1, 3392:1}, sobró {100000:1}; F62 real 71615,02 (no encontramos el «Saldo» de anoche); el cliente no escribió precio (ENVIOU vacío). Taxas reales 2,13 y 2,12.
3. Por cada diferencia encuentra la CAUSA mirando el chat (cómo escribe ese cliente los pedidos: «10mil», «10.000», en audio, en foto, en otro mensaje; quién los pone; dónde está el saldo de ayer). Si es una forma de escribir que el programa no lee, arréglalo en llenar_caixa.py de forma GENERAL (que no dañe a HELIO y KARINA: corre después `python RONALD\_analisis\comparar.py` o las pruebas que nombra la receta y di x de y antes/después).
4. NO adivines montos: lo que no está en el chat queda POR CONFIRMAR y se dice.
5. COMPARACION.md: una fila por grupo: pedidos acertados x/y, F62 y F65 nuestro vs Sibie, diferencia en Bs, causa en una frase simple, ¿error nuestro, de Sibie o dato que falta?
6. Al final: RESULTADO en `ENCARGOS\RESULTADO_cierre_0112_comparar.md` (cifras comprobadas, qué arreglaste con respaldo, qué falta) y una línea en `RETOMAR.md`.
Si Dota 2 (dota2.exe) está abierto, pausa lo pesado (OCR).
