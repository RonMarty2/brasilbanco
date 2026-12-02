# JAPA y STALIN · cierre 01-12 · prueba de fuego (no se envió nada)

> 01/12/2026 noche. Solo lectura de archivos ya bajados. No se tocó WhatsApp, celular ni Chrome. `llenar_caixa.py` no se editó ni hizo falta correrlo: no apareció el comprobante, así que no hay `nuestra2\`.

## Resultado

| Grupo | F65 nuestra (recalculada con LibreOffice) | Sibie | Dif antes | Dif después | Estado |
|---|---:|---:|---:|---:|---|
| JAPA | −29.820,00 | 0,00 (M14 = 0) | −29.820,00 | −29.820,00 (sin cambio) | **POR CONFIRMAR** |
| STALIN | −1.099,99 | 0,01 (M14 = −0,01) | −1.100,00 | −1.100,00 (sin cambio) | **POR CONFIRMAR** |

Pedidos y pagos nuestros coinciden con Sibie (1/1 en cada grupo). Lo único que falta en cada uno es la foto del Pix del cliente.

## Dónde se buscó (sin éxito)
- `cierre_01-12\_tmp\JAPA.zip` y `STALIN.zip`: todo archivo del zip está nombrado en el chat. Los únicos del 01-12 son nuestros pagos QR (JAPA: `IMG-20261201-WA0131/0143`, BancoSol 29.820 Bs; STALIN: `IMG-20261201-WA1063/1064`, Económico 1.099,99 Bs). Ningún Pix.
- Los 24 zips de `cierre_01-12\_tmp` y `chats_con_fotos\_tmp`: los `IMG-20261201-WA01xx` y `WA10xx` cercanos a esas horas son todos de otros grupos (Arthur, Karina, Samuel, Richard, Lidiane).
- `chats_con_fotos\` (solo LIDIANE tiene fotos del 01-12) y `wa_vivo\` (lector de la PC): no tiene carpeta JAPA ni STALIN; `JAPONESA` y `J` son otros grupos (otros números). Los números `+591 67771753` y `+55 65 9958-7055` no aparecen.
- Conclusión: WhatsApp no bajó esas fotos en el celular («Multimedia omitido» = nunca se descargaron), por eso no están en ningún zip.

## Qué archivo falta, exactamente
- **JAPA:** comprobante Pix de **14.000,00 R$** (Sibie lo pone a 2,13 = 29.820,00 Bs), enviado por **+591 67771753** el 01/12 a las **10:42** o **10:49** (hora Bolivia; en el comprobante sale 1 h más). Hay 3 «Multimedia omitido» de ese número: 10:42 (uno) y 10:49 (dos). Uno de ellos es el Pix; los otros probablemente el QR a pagar.
- **STALIN:** comprobante Pix de **516,43 R$** (Sibie lo pone a 2,13 = 1.100,00 Bs), enviado por **+55 65 9958-7055** el 01/12 a las **16:39** (el «Multimedia omitido» justo antes del QR y de «1100 bs nesse qr»).

## Cómo cerrarlo
Abrir esos mensajes en el celular para que se descarguen y volver a exportar esos dos grupos «con archivos» (o sacar los comprobantes del extracto del banco). Con la foto, correr `llenar_caixa.py ... --chatpix <zip nuevo>` a `<GRUPO>\nuestra2\`: debería dar F65 = 0,00 (JAPA) y 0,01 (STALIN), igual que Sibie. No se puso el monto a mano: sale solo de Sibie, y la caja nuestra se arma a ciegas.
