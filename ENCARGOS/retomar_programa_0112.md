# Encargo · Banco: terminar el programa (hoja por cliente y CAIXA) (01-12 tarde, copiloto)
Zona ÚNICA: `RONALD\_analisis\llenar_cliente.py`, `llenar_caixa.py` y sus pruebas, `SAAS\comparar.py`. NO tocas el celular, los chats ni `LO_QUE_FALTA_APRENDER.md` (salvo la fila 3 al final).

1. Revisa el parche que dejó agy y nadie aplicó: `delegar\_TRABAJO_AGY\20261201-132828_codigo` (RESPUESTA*.md, SEGUNDA.md con los 6 casos borde, DIFF.txt) y la auditoría `20261201-134740_auditoria\RESPUESTA.md`. Decide qué entra; respaldo `.bak_0112t` antes de aplicar.
2. Valida con `RONALD\_analisis\probar_cliente_completo.py` (6 casos borde, 9 hojas con precios/pagos) y `probar_18_hojas.py` (hoy 13/18). Meta: 18/18 o cada falla explicada con su causa (dato que falta vs error del programa).
3. CAIXA (`ENCARGOS\RESULTADO_programa.md`): ya lee el precio de la mañana (13/18 A1). Falta entender las diferencias de 03.09 (pedido 1000, precios 2,40/2,405), 02.09, 01.09, 31.08 y los 4 días «POR CONFIRMAR» (21.08, 28.08, 30.09, 20.10). Probar que 12.09 y 21.10 siguen en 0,00.
4. Relevo anterior de esta zona: `_AGENTES_CENTRAL\relevos\2a4063f4.md` y `a4f1ee05.md`.
5. Final: `ENCARGOS\RESULTADO_programa_tarde.md` con tabla antes/después y fila 3 de `LO_QUE_FALTA_APRENDER.md` actualizada.

## Rutas en ESTA PC (RONMARTY)
Los relevos de esta mañana se hicieron en la portátil y nombran otras rutas. Aquí:
- `C:\SynologyDrive\SynologyDrive\brasilbanco` -> `C:\Users\lmigu\SynologyDrive\10.TRABAJO_LOCAL\brasilbanco`
- `C:\Users\lmigu\SynologyDrive\_AGENTES_CENTRAL` -> `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL`
- `C:\Users\lmigu\brasil_fotos_local\chats_con_fotos` NO existe en esta PC (los 3 chats bajados están en la portátil).
Estado general: `C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\relevos\retomar_brasilbanco_0112.md`. Lista maestra: `LO_QUE_FALTA_APRENDER.md`.
Reglas de Ronald: es nuevo en el negocio (explicar simple); no preguntar cómo aprender, comprobar con archivos (x de y); respaldo antes de editar; si Dota 2 (dota2.exe) se abre, pausar lo pesado.
Al terminar: escribe tu RESULTADO en `ENCARGOS\RESULTADO_<zona>.md` (qué quedó COMPROBADO con cifras, qué falta y por qué) y una línea en `RETOMAR.md`.


## REAPERTURA 16:30 (copiloto)
La ventana anterior (d48735dc) se cerró a las 16:10 sin entregar. Su último paso: aplicar a llenar_cliente.py el parche ya entregado en delegar\_TRABAJO_AGY\20261201-132828_codigo (había un problema de fin de línea que cortaba el final del script). Antes de nada MIRA si ese parche ya quedó aplicado (no lo apliques dos veces) y sigue desde ahí. NO toques los Pix ni los chats (otra ventana).
