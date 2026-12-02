# Corrección 2 · app pix · tu entrega NO compila
Revisión del copiloto (pytest a mano): `backend/pix_bb.py` da `SyntaxError: unterminated triple-quoted string literal (detected at line 2848)`; ninguna prueba corre. Dijiste SUCCESS sin que pasaran las pruebas.
1. Busca la cadena «"""» que quedó abierta (probablemente en el bloque nuevo de marcas, cerca de las líneas 514-600, o un docstring duplicado) y arréglala sin cambiar lo demás.
2. Corre `python -m pytest -q -p no:cacheprovider backend/tests/test_pix.py` desde `copia` con BRASILBANCO_RAIZ puesto, y pega en ENTREGA_AGY.md la última línea REAL de la salida (n passed). Las 15 pruebas deben pasar, incluida test_15_marcas_conferencia_x_2_monto_y_ambigua.
3. Solo tu zona: backend/pix_bb.py, backend/tests/test_pix.py, frontend_pwa/pix.*.
