# RESULTADO · apps del programa 01-12 (revisión y aplicación por Claude, copiloto 2452e15d)

## Tabla de estado

| App | Última entrega agy | pytest en la copia (corrido por Claude) | Arreglos de Claude en la copia | ¿Aplicada al proyecto? |
|---|---|---|---|---|
| 1 Cierre | 20261201-185217_codigo v6 (SUCCESS) | 5/5 (HELIO 21.10 dif 0,00; KARINA/LIDIANE 30.11; día vacío) | ver abajo | SÍ |
| 2 Hoja cliente | 20261201-190705_codigo v5 (SUCCESS, segunda lectura atendida) | 10/10 (Yanailde 28.11 exacto + regresiones) | ninguno (revisado) | SÍ |
| 3 Pix/BB/abiertos | 20261201-194013_codigo v4 (marcas x/2) | 15/15 (incluye test_15 marcas x / 2 / monto con 2 / ambigua) | ninguno (el SyntaxError ya estaba arreglado en v4; compila) | SÍ |
| 5 Tablero jefe | 20261201-191332_codigo v1 | 6/6 | ver abajo | SÍ |
| 4 José | — | — | no empezada (por encargo) | NO |

## Qué revisé (segunda lectura de Claude)
- **Cierre:** `app.js`, `index.html`, `manifest.json`, `sw.js` IDÉNTICOS al original (la app de celular vieja sigue entera). `runpy`/parches de `builtins` eliminados: `llenar_caixa.py` corre con `subprocess.run` (timeout 300 s) en carpeta temporal bajo `SAAS/salidas/<fecha>/cierre/`; fallo = duda del grupo. Verifiqué contra `llenar_caixa.py` que la segunda lectura agy exageraba: con `--chatpix` el chat se lee del zip (no falla), no importa módulos hermanos, el caché OCR vive junto al zip. `main.py`: solo agrega import + rutas `/api/cierre/*`.
- **Hoja:** sin parche global de `glob`, chat solo por nombre dentro de `RONALD/_chats/` (sin `..`), sin `Authorization`, año del archivo, saldo con signo del chat. Escribe su Excel en `RONALD/_pruebas/<cliente> <fecha> (armada).xlsx` (misma convención que las pruebas de 18 hojas).
- **Pix:** compila; prueba de marcas cubre x, X, 2 marca inicio/final, R$ 200,00 / 2.250,00 / R$ 2,00 que SÍ suman, ambiguas a POR CONFIRMAR; también en tabla BB pegada. Sin red ni escritura a disco.
- **Jefe:** formato JSON del docstring coincide con el JSON que escribe el cierre (moneda «Bs»).

## Arreglos de Claude en las copias (respaldo `*.bak_0112claude` en cada copia)
1. `cierre.py`: montos del chat tipo «1.500» se leían 1,5 → ahora `_parse_num_bs` (1500) en `_extraer_saldo_mensaje` y en «a x b = c». (Los números del stdout del motor siguen con `_parse_num`, a propósito.)
2. `cierre.py`: bloque con pedidos y SIN Pix daba saldo 0 → ahora `-Bs` (igual que la caja real); solo afecta el respaldo cuando el motor no imprime el total.
3. `jefe.html`: la clase `hidden` no ocultaba nada sin internet (Tailwind por CDN) → `.oculto, .hidden {display:none}`.
Tras los arreglos: cierre 5/5 y tablero 6/6 otra vez.

## Aplicado al proyecto (brasilbanco)
- Nuevos: `backend/{cierre,hoja_cliente,pix_bb,tablero}.py`, `backend/tests/{test_cierre,test_hoja,test_pix,test_tablero}.py` + `tests/ejemplos_tablero/`, `frontend_pwa/{inicio,cierre,hoja,pix,jefe}.html` + `.js`. Ninguno existía antes (nada pisado).
- `backend/main.py`: respaldo `backend/main.py.bak_0112apps`; = main del cierre (rutas `/api/cierre/*`) + `include_router` de hoja (`/api/hoja`), pix (`/api/pix`) y jefe (`/api/jefe`).
- NO tocados: `app.js`, `index.html`, `manifest.json`, `sw.js`, `RONALD/_analisis/llenar_caixa.py`, `brasil_fotos_local/cierre_01-12/`, `RONALD/_lector_wa/`.
- Para deshacer: `copy backend\main.py.bak_0112apps backend\main.py` y borrar los archivos nuevos de la lista.

## Prueba en el proyecto real
`python -m pytest backend\tests\test_cierre.py backend\tests\test_hoja.py backend\tests\test_pix.py backend\tests\test_tablero.py -q` → **36 passed, 0 failed** (1 warning menor de StarletteDeprecationWarning, 2 min 34 s; corrido 01-12 23:26 por agy 6e17b9d0).

## Queda pendiente
- `inicio.html` todavía muestra Jefe / Anotar Pix / Extracto BB como «En construcción» y no hay botón a `hoja.html`: falta enlazar las 3 pantallas ya hechas (cambio chico).
- `index.html` (app vieja) no enlaza a `inicio.html` (se dejó intacto a propósito).
- Las rutas nuevas no piden usuario (`Depends(usuario_actual)`), a diferencia de las viejas: decidir si se exige login.
- `requirements.txt` no lista `openpyxl` ni `httpx` (los tests los usan).
- Los tests del cierre corren el `llenar_caixa.py` vivo (que otro agente está editando): si cambia, re-correr `test_cierre.py`.
- App 4 José: sin empezar.
