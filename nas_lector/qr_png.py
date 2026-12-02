"""Deja el QR de WhatsApp Web como PNG en /data/wa_vivo/QR_NAS.png y espera la vinculacion.
SOLO LEER: no escribe ni envia nada en WhatsApp. Max 15 min; el QR se refresca cada ~20 s."""
import os
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

PERFIL = os.environ.get("PERFIL", "/data/wa_perfil")
SALIDA = Path(os.environ.get("QR_PNG", "/data/wa_vivo/QR_NAS.png"))
LIMITE = int(os.environ.get("QR_MAX_SEG", "900"))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36")


def main() -> int:
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PERFIL, headless=True, user_agent=UA,
            viewport={"width": 1280, "height": 900},
            args=["--disable-dev-shm-usage"])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://web.whatsapp.com/", wait_until="domcontentloaded")
        inicio = time.time()
        while time.time() - inicio < LIMITE:
            if page.locator("#pane-side").count():
                print("[qr] VINCULADO: sesion guardada en", PERFIL, flush=True)
                if SALIDA.exists():
                    SALIDA.replace(SALIDA.with_suffix(".usado.png"))
                ctx.close()
                return 0
            canvas = page.locator("canvas[aria-label], div[data-ref] canvas").first
            if canvas.count():
                canvas.screenshot(path=str(SALIDA))
                print(f"[qr] QR guardado en {SALIDA} ({int(time.time() - inicio)} s)", flush=True)
            else:
                print("[qr] cargando...", flush=True)
            time.sleep(15)
        print("[qr] 15 min sin escanear: salgo sin error. Volver a correr MODO=qr.", flush=True)
        ctx.close()
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
