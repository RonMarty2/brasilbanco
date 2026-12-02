#!/bin/sh
# Uso (Git Bash en la PC):  sh subir_nas.sh <usuario_ssh_nas> [construir|qr]
#   sin 2.o argumento: solo copia (respaldo previo de la carpeta del NAS si ya existe).
#   construir: copia + docker compose build (NO arranca).   qr: copia + build + arranca en MODO=qr (deja QR_NAS.png).
# Copiar el lector SOLO cuando RESULTADO_lector_nas_0112.md marque el paso 2 como APROBADO.
set -e
U="$1"; ACCION="$2"
[ -z "$U" ] && { echo "Falta el usuario SSH del NAS"; exit 1; }
NAS="$U@100.112.204.87"; K="$HOME/.ssh/id_ed25519_nas"; O="-o ConnectTimeout=10"
B="C:/Users/lmigu/SynologyDrive/10.TRABAJO_LOCAL/brasilbanco"; D=/volume1/docker/lector_wa
if tasklist 2>/dev/null | grep -qi dota2.exe; then echo "Dota 2 abierto: no subo nada ahora."; exit 3; fi
ssh -i "$K" $O "$NAS" "[ -d $D ] && cp -a $D $D.bak_\$(date +%d%m_%H%M) || true; mkdir -p $D/lector $D/wa_perfil $D/wa_vivo"
tar -C "$B/nas_lector" -cf - Dockerfile docker-compose.yml entrada.sh qr_png.py | ssh -i "$K" $O "$NAS" "tar -xf - -C $D"
tar -C "$B/RONALD/_lector_wa" -cf - comun.py lector_wa.py exportar_dia.py | ssh -i "$K" $O "$NAS" "tar -xf - -C $D/lector"
echo "Copiado a $D"
if [ "$ACCION" = "construir" ] || [ "$ACCION" = "qr" ]; then
  ssh -t -i "$K" $O "$NAS" "free -m | awk '/Mem:/{if(\$7<600){print \"RAM libre \"\$7\" MB < 600: no construyo\"; exit 1}}' && cd $D && sudo docker compose build"
fi
if [ "$ACCION" = "qr" ]; then
  ssh -t -i "$K" $O "$NAS" "cd $D && sudo MODO=qr docker compose up -d && echo 'QR en $D/wa_vivo/QR_NAS.png (escanear antes de 15 min)'"
fi
