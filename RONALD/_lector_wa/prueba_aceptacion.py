# -*- coding: utf-8 -*-
"""PRUEBA DE ACEPTACIÓN del lector de WhatsApp (ENCARGOS\\lector_whatsapp_pc_0112.md §LISTA COMPLETA,
ENCARGOS\\lector_nas_0112.md paso 2). Creada 01-12-2026.

Para cada grupo de cierre_01-12 que tiene chat\\ (exportado del celular):
  LECTOR:     wa_vivo\\<G>\\mensajes.jsonl -> exportar_dia.py <dia> <G> --salida <tmp> -> llenar_caixa.py (COPIA) --chatpix
  EXPORTADO:  cierre_01-12\\<G>\\nuestra\\chat_<G>.zip (copia, con su _ocr_chat.csv) -> llenar_caixa.py (COPIA) --chatpix
  Ambas cajas se recalculan con LibreOffice headless y se comparan:
  pedidos (montos en Bs, filas 3-45), F65, filas vacías y horas 00:00 del lector, mensajes y adjuntos del día.

Solo LEE wa_vivo y cierre_01-12. Todo lo que escribe va a una carpeta temporal (se imprime al final).
NO edita lector_wa.py, comun.py, exportar_dia.py ni llenar_caixa.py (este último se COPIA y se ejecuta la copia).

Uso:
  python prueba_aceptacion.py                      # todos los grupos con chat\\
  python prueba_aceptacion.py --grupos ADRIANO,ORION
  python prueba_aceptacion.py --dia 01-12 --salida-md <archivo.md>
Exit 0 solo si TODOS los grupos dan OK.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RON = AQUI.parent
LLENAR = RON / "_analisis" / "llenar_caixa.py"
PLANTILLA = RON / "CAIXA EM BRANCO 2.xlsx"
EXPORTAR = AQUI / "exportar_dia.py"
BASE = Path(r"C:\Users\lmigu\brasil_fotos_local")
WA_VIVO = BASE / "wa_vivo"
SOFFICE = Path(r"C:\Program Files\LibreOffice\program\soffice.exe")
NOWIN = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW: sin ventanas negras
RX = re.compile(r"^(\d+/\d+/\d{4}), (\d\d:\d\d) - ([^:]+): (.*)$")
COLS_PEDIDO = ["D", "J", "P", "V", "AB", "AH", "AN"]

sys.path.insert(0, str(AQUI))
from exportar_dia import cargar_mensajes, parsear_dd_mm  # noqa: E402  (solo lectura)


def esperar_dota():
    """Regla 29-11: con dota2.exe abierto no se corre nada pesado (OCR, LibreOffice)."""
    avisado = False
    while True:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq dota2.exe"], capture_output=True, creationflags=NOWIN)
        if b"dota2.exe" not in (r.stdout or b"").lower():
            return
        if not avisado:
            print("dota2.exe abierto: prueba en pausa hasta que se cierre el juego...", flush=True)
            avisado = True
        time.sleep(30)


def leer_chat_dia(texto: str, fecha_wa: str):
    """Mensajes del día (formato Exportar chat) -> (n_mensajes, n_adjuntos sin xlsx, n_vacias, n_omitidos)."""
    n = adj = vac = omi = 0
    for linea in texto.replace("\u200e", "").splitlines():
        m = RX.match(linea)
        if not m or m.group(1) != fecha_wa:
            continue
        n += 1
        cuerpo = m.group(4)
        if "(archivo adjunto)" in cuerpo and not re.search(r"\.xlsx?\s*\(archivo adjunto\)", cuerpo, re.I):
            adj += 1
        if not cuerpo.strip():
            vac += 1
        if "<Multimedia omitido>" in cuerpo:
            omi += 1
    return n, adj, vac, omi


def txt_de_zip(zp: Path) -> str:
    with zipfile.ZipFile(zp) as z:
        return z.read(next(x for x in z.namelist() if x.endswith(".txt"))).decode("utf-8")


def correr_llenar(arbol: Path, nombre_chat: str, dia_wa: str, zip_path: Path, log: Path) -> tuple[Path | None, str]:
    """Copia llenar_caixa.py + plantilla en <arbol>\\RONALD\\ y ejecuta la COPIA. Devuelve (xlsx, stdout)."""
    ron = arbol / "RONALD"
    (ron / "_analisis").mkdir(parents=True, exist_ok=True)
    shutil.copy2(LLENAR, ron / "_analisis" / "llenar_caixa.py")
    shutil.copy2(PLANTILLA, ron / PLANTILLA.name)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(ron / "_analisis" / "llenar_caixa.py"), nombre_chat, dia_wa,
                        "--chatpix", str(zip_path)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env, cwd=str(arbol), creationflags=NOWIN, timeout=1800)
    salida = r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr.strip() else "")
    log.write_text(salida, encoding="utf-8")
    m = re.search(r"^ARCHIVO (.+\.xlsx)\s*$", r.stdout, re.M)
    return (Path(m.group(1).strip()) if m and r.returncode == 0 else None), salida


def recalcular(xlsxs: list[Path], destino: Path, perfil: Path) -> None:
    """LibreOffice headless recalcula y guarda copias en <destino> (mismo nombre)."""
    if not xlsxs:
        return
    destino.mkdir(parents=True, exist_ok=True)
    cmd = [str(SOFFICE), f"-env:UserInstallation={perfil.as_uri()}", "--headless", "--norestore",
           "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", str(destino)] + [str(x) for x in xlsxs]
    subprocess.run(cmd, capture_output=True, creationflags=NOWIN, timeout=600)


def leer_caja(xlsx: Path):
    import openpyxl
    ws = openpyxl.load_workbook(xlsx, data_only=True).active
    ped = []
    for c in COLS_PEDIDO:
        for r in range(3, 46):
            v = ws[f"{c}{r}"].value
            if isinstance(v, (int, float)) and v:
                ped.append(round(float(v), 2))
    f65 = ws["F65"].value
    return Counter(ped), (round(float(f65), 2) if isinstance(f65, (int, float)) else None)


def fmt(v):
    return "-" if v is None else f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def probar_grupo(g: str, dia: datetime.date, cierre: Path, tmp: Path) -> dict:
    dd_mm = dia.strftime("%d-%m")
    dia_wa = f"{dia.day}/{dia.month}/{dia.year}"
    dia_arg = dia.strftime("%d/%m/%Y")
    res = {"grupo": g, "notas": []}
    gt = tmp / g
    gt.mkdir(parents=True, exist_ok=True)

    # --- EXPORTADO (referencia) ---
    zexp_orig = cierre / g / "nuestra" / f"chat_{g}.zip"
    if not zexp_orig.exists():
        res["notas"].append(f"sin {zexp_orig.name} en nuestra\\")
        res["ok"] = False
        return res
    dexp = gt / "exportado"
    dexp.mkdir(exist_ok=True)
    zexp = dexp / zexp_orig.name
    shutil.copy2(zexp_orig, zexp)
    ocr = zexp_orig.parent / "_ocr_chat.csv"
    if ocr.exists():
        shutil.copy2(ocr, dexp / "_ocr_chat.csv")  # caché de OCR: copia, el original no se toca
    res["msg_e"], res["adj_e"], _, res["omi_e"] = leer_chat_dia(txt_de_zip(zexp), dia_wa)
    nombre = f"{g} - NC VARGAS.txt"
    esperar_dota()
    res["xlsx_e"], _ = correr_llenar(dexp, nombre, dia_arg, zexp, gt / "llenar_exportado.log")
    if res["xlsx_e"] is None:
        res["notas"].append("llenar_caixa falló con el exportado (ver llenar_exportado.log)")

    # --- LECTOR ---
    jsonl = WA_VIVO / g / "mensajes.jsonl"
    if not jsonl.exists():
        res["notas"].append("el lector no tiene este grupo (sin wa_vivo\\%s\\mensajes.jsonl)" % g)
        res["sin_lector"] = True
        return res
    msgs = cargar_mensajes(jsonl)
    res["hora00"] = sum(1 for m in msgs if (m.get("_date") in (dia, None)) and m.get("_hora") in ("00:00", ""))
    res["sin_fecha"] = sum(1 for m in msgs if m.get("_date") is None)
    res["vacias_jsonl"] = sum(1 for m in msgs if m.get("_date") == dia and not (m.get("texto") or "").strip()
                              and not m.get("media") and m.get("tipo") != "excel_operadora")
    dlec = gt / "lector"
    dlec.mkdir(exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(EXPORTAR), dd_mm, g, "--anio", str(dia.year), "--datos", str(WA_VIVO),
                        "--salida", str(dlec)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=env, creationflags=NOWIN)
    (gt / "exportar_dia.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    zlec = dlec / f"{g}_{dd_mm}.zip"
    if r.returncode != 0 or not zlec.exists():
        res["notas"].append("exportar_dia.py falló (ver exportar_dia.log)")
        return res
    res["msg_l"], res["adj_l"], vac_txt, res["omi_l"] = leer_chat_dia(txt_de_zip(zlec), dia_wa)
    res["vacias"] = max(vac_txt, res["vacias_jsonl"])
    esperar_dota()
    res["xlsx_l"], _ = correr_llenar(dlec, nombre, dia_arg, zlec, gt / "llenar_lector.log")
    if res["xlsx_l"] is None:
        err = [x for x in _.strip().splitlines() if x.strip()]
        res["notas"].append("llenar_caixa no pudo armar la caja con lo del lector: " + (err[-1][:120] if err else "?"))
    return res


def evaluar(res: dict) -> None:
    if res.get("sin_lector") or "msg_l" not in res:
        res["ok"] = False
        return
    fallas = []
    pe, pl = res.get("ped_e"), res.get("ped_l")
    if pe is None or pl is None or pe != pl:
        fallas.append("pedidos")
        if pe is not None and pl is not None:
            falt, sobr = pe - pl, pl - pe
            if falt:
                res["notas"].append("faltan pedidos " + ", ".join(fmt(k) for k in sorted(falt.elements())))
            if sobr:
                res["notas"].append("sobran pedidos " + ", ".join(fmt(k) for k in sorted(sobr.elements())))
    fe, fl = res.get("f65_e"), res.get("f65_l")
    if fe is None or fl is None or abs(fe - fl) > 0.005:
        fallas.append("F65")
    if res.get("vacias"):
        fallas.append("vacías")
    if res.get("hora00"):
        fallas.append("00:00")
    if res.get("adj_l", 0) < res.get("adj_e", 0):
        fallas.append("adjuntos")
    if res.get("msg_l", 0) < res.get("msg_e", 0):
        fallas.append("mensajes")
    if res.get("sin_fecha"):
        res["notas"].append(f"{res['sin_fecha']} mensajes sin fecha legible (exportar_dia los descarta)")
    res["fallas"] = fallas
    res["ok"] = not fallas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Prueba de aceptación del lector de WhatsApp vs chat exportado.")
    ap.add_argument("--dia", default="01-12", help="dd-mm (default 01-12)")
    ap.add_argument("--anio", type=int, default=2026)
    ap.add_argument("--grupos", default="", help="Lista separada por comas (default: todos con chat\\)")
    ap.add_argument("--cierre", default=None, help="Carpeta de cierre (default: brasil_fotos_local\\cierre_<dd-mm>)")
    ap.add_argument("--salida-md", default=None, help="Escribe también la tabla en este .md")
    ap.add_argument("--tmp", default=None, help="Carpeta temporal (default: %%TEMP%%\\prueba_lector_<hora>)")
    a = ap.parse_args(argv)

    dia = parsear_dd_mm(a.dia, anio=a.anio)
    cierre = Path(a.cierre) if a.cierre else BASE / f"cierre_{dia.strftime('%d-%m')}"
    todos = sorted(p.name for p in cierre.iterdir() if p.is_dir() and (p / "chat").is_dir())
    grupos = [x.strip().upper() for x in a.grupos.split(",") if x.strip()] or todos
    desconocidos = [x for x in grupos if x not in todos]
    if desconocidos:
        print("Grupos sin chat\\ en", cierre, ":", ", ".join(desconocidos))
        return 2
    tmp = Path(a.tmp) if a.tmp else Path(tempfile.gettempdir()) / ("prueba_lector_" + time.strftime("%d%m_%H%M%S"))
    tmp.mkdir(parents=True, exist_ok=True)
    print(f"Prueba de aceptación {dia:%d-%m-%Y} · {len(grupos)} grupos · temporal: {tmp}", flush=True)

    resultados = []
    for i, g in enumerate(grupos, 1):
        print(f"[{i}/{len(grupos)}] {g} ...", flush=True)
        try:
            resultados.append(probar_grupo(g, dia, cierre, tmp))
        except Exception as e:  # un grupo roto no frena a los demás
            resultados.append({"grupo": g, "notas": [f"ERROR {type(e).__name__}: {e}"], "ok": False})

    # Recalcular con LibreOffice (una sola llamada por lado)
    esperar_dota()
    print("Recalculando con LibreOffice headless...", flush=True)
    perfil = tmp / "_lo_perfil"
    for lado in ("e", "l"):
        xs = [r[f"xlsx_{lado}"] for r in resultados if r.get(f"xlsx_{lado}")]
        dest = tmp / f"_recalc_{lado}"
        # nombres repetidos entre grupos no hay (CAIXA_<G>_...), pero cada lado va a su carpeta
        recalcular(xs, dest, perfil)
        for r in resultados:
            x = r.get(f"xlsx_{lado}")
            if not x:
                continue
            rc = dest / x.name
            if not rc.exists():
                r["notas"].append(f"LibreOffice no recalculó {x.name}")
                continue
            r[f"ped_{lado}"], r[f"f65_{lado}"] = leer_caja(rc)

    for r in resultados:
        evaluar(r)

    cab = "| Grupo | Pedidos lector/exportado | F65 lector/exportado | Vacías | 00:00 | Mensajes x/y | Adjuntos x/y | OK | Notas |"
    sep = "|---|---|---|---:|---:|---|---|---|---|"
    filas = [cab, sep]
    for r in resultados:
        pl = sum(r["ped_l"].values()) if r.get("ped_l") is not None else "-"
        pe = sum(r["ped_e"].values()) if r.get("ped_e") is not None else "-"
        notas = list(r.get("notas", []))
        if r.get("fallas"):
            notas.insert(0, "falla: " + ", ".join(r["fallas"]))
        filas.append("| {g} | {pl}/{pe} | {fl} / {fe} | {v} | {h} | {ml}/{me} | {al}/{ae} | {ok} | {n} |".format(
            g=r["grupo"], pl=pl, pe=pe, fl=fmt(r.get("f65_l")), fe=fmt(r.get("f65_e")),
            v=r.get("vacias", "-"), h=r.get("hora00", "-"), ml=r.get("msg_l", "-"), me=r.get("msg_e", "-"),
            al=r.get("adj_l", "-"), ae=r.get("adj_e", "-"), ok="OK" if r.get("ok") else "NO",
            n="; ".join(notas).replace("|", "/")))
    n_ok = sum(1 for r in resultados if r.get("ok"))
    resumen = f"**{n_ok}/{len(resultados)} grupos OK** · temporal: `{tmp}`"
    tabla = "\n".join(filas)
    print()
    print(tabla)
    print()
    print(resumen)
    (tmp / "tabla.md").write_text(tabla + "\n\n" + resumen + "\n", encoding="utf-8")
    (tmp / "resultados.json").write_text(json.dumps(
        [{k: (str(v) if isinstance(v, (Path, Counter)) else v) for k, v in r.items()} for r in resultados],
        ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    if a.salida_md:
        Path(a.salida_md).write_text(tabla + "\n\n" + resumen + "\n", encoding="utf-8")
    return 0 if n_ok == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
