#!/bin/sh
# MODO=qr      -> abre WhatsApp Web headless, guarda /data/wa_vivo/QR_NAS.png y espera la vinculacion (max 15 min).
# MODO=vigilar -> entre HORA_INICIO y HORA_FIN corre el lector cada MINUTOS (SOLO LEER).
if [ "$MODO" = "qr" ]; then exec python /app/qr_png.py; fi
while true; do
  H=$(date +%-H)
  if [ "$H" -ge "$HORA_INICIO" ] && [ "$H" -lt "$HORA_FIN" ]; then
    python /app/lector/lector_wa.py --una-vuelta --datos /data/wa_vivo --perfil /data/wa_perfil --esperar-qr 60 \
      || echo "[entrada] vuelta con error $(date)"
    sleep $((MINUTOS*60))
  else
    echo "[entrada] fuera de horario (${H} h), duermo 10 min"; sleep 600
  fi
done
