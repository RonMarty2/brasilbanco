> **POSTERGADO (Ronald 01-12 ~13:20): «mejor dejemos esta idea para después porque tengo pensado hacerlo directo en la PC teniendo instalado WhatsApp Web». NO hacer ahora.**
# Encargo (copiloto, 01-12 ~13:15): copiar solas las fotos de cada día — Ronald eligió A (el celular queda conectado a la PC)
Zona: el celular (adb). Lo hace la MISMA ventana que exporta los chats, cuando termine la exportación (dos ventanas no usan adb a la vez).
1. Script RONALD\_analisis\fotos_del_dia.py [dd.mm.aaaa] (por defecto hoy): adb (capturador\herramientas\scrcpy\adb.exe) SOLO lista y copia (adb pull) de las carpetas de medios de WhatsApp del celular (Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Images y WhatsApp Documents) los archivos de ESE día (nombre IMG-AAAAMMDD-*/DOC… o fecha del archivo) a C:\Users\lmigu\brasil_fotos_local\<aaaa-mm-dd>\. Nunca abre WhatsApp, nunca toca la pantalla, nunca borra nada del celular. Si el celular no está: lo dice en una línea y sale.
2. Probarlo con un día de la muestra (ej. 28-11) y con hoy; anotar cuántos archivos y cuánto pesan.
3. Si Ronald lo usa todos los días: tarea programada de Windows a las 21:00 (SOLO después de probar; Dota 2 abierto = no corre). Dejar el comando para crearla en RESULTADO_fotos_dia.md; si un control bloquea crearla, dejar el texto exacto para que Ronald lo pegue con «!».
4. Cruce de cada foto con su grupo por hora (líneas «<Multimedia omitido>» del chat de texto): probar con 28-11 y medir aciertos x de y.
Al terminar: fila en el Registro de COMO_SE_LLENA.md y ENCARGOS\RESULTADO_fotos_dia.md (5 líneas).
