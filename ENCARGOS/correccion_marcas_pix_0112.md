# Corrección · app pix (Conferencia) · marcas «x» y «2» · 01-12

Usa la receta ejecutor-agy (C:\Users\lmigu\SynologyDrive\12.NUBES\_AGENTES_CENTRAL\skills\ejecutor-agy\SKILL.md).
Regla nueva de la empresa (caixa-diaria, sección «Lección 01-12»: brasilbanco\.claude\skills\caixa-diaria\SKILL.md):
en las listas que escriben Romer y Nicol (Conferencia), un pago marcado con «x» NO entró a la cuenta y uno marcado con «2» es DUPLICADO. Ninguno de los dos se suma.

1. En pix_bb.py, al leer cada línea de pago de la lista de Conferencia, detecta la marca (x / X / 2 como marca separada del monto, al inicio o al final de la línea; ojo: un «2» que es parte del monto NO es marca). Esos pagos salen en la conferencia con estado «NO ENTRÓ» o «DUPLICADO» y NO cuentan en el total.
2. Si no sabes con seguridad si un «2» es marca o monto: estado «POR CONFIRMAR», tampoco se suma, y se muestra.
3. Pruebas en tests/test_pix.py: una línea con x, una con 2 como marca, una con monto que contiene 2 (p. ej. «R$ 200,00») que SÍ se suma, una ambigua.
4. Solo tu zona: backend/pix_bb.py, backend/tests/test_pix.py, frontend_pwa/pix.* (mostrar el estado). Nada de fechas fijas.
5. ENTREGA_AGY.md: qué cambiaste y qué prueba cubre cada caso.
