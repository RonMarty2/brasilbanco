# Lector WhatsApp (SOLO LEER) para Synology DS218+ (x86_64). Chromium headless de Playwright.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright TZ=America/La_Paz
RUN apt-get update && apt-get install -y --no-install-recommends tzdata fonts-noto-color-emoji \
    && pip install --no-cache-dir playwright==1.48.0 openpyxl \
    && playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/* /root/.cache
WORKDIR /app
# El codigo del lector NO va en la imagen: se monta en /app/lector (volumen) para cambiarlo sin reconstruir.
COPY qr_png.py entrada.sh /app/
RUN sed -i 's/\r$//' /app/entrada.sh && chmod +x /app/entrada.sh
ENTRYPOINT ["/app/entrada.sh"]
