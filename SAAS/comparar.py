# Pantalla «Comparar» (paso 1 de PLAN.md, 01-12-2026): la CAIXA hecha a mano contra la del programa. Todo queda en esta PC.
# uso: doble clic en COMPARAR.bat   |   python comparar.py "<caja>.xlsx" "<chat con fotos>.zip" [--no-abrir]
# No cambia el motor (RONALD/_analisis/llenar_caixa.py) ni la caja hecha a mano: solo los lee.
import contextlib, html, io, os, re, runpy, sys, traceback, webbrowser, zipfile
from collections import Counter
import openpyxl

AQUI = os.path.dirname(os.path.abspath(__file__))
RON = os.path.join(os.path.dirname(AQUI), 'RONALD')
MOTOR = os.path.join(RON, '_analisis', 'llenar_caixa.py')
SALIDA = os.path.join(os.path.expanduser('~'), 'brasil_fotos_local', 'comparar')  # fuera de SynologyDrive: lleva fotos
COLS = [('A', 'B', 'D'), ('G', 'H', 'J'), ('M', 'N', 'P'), ('S', 'T', 'V'), ('Y', 'Z', 'AB'), ('AE', 'AF', 'AH'), ('AK', 'AL', 'AN')]
IMAGEN = ('.jpg', '.jpeg', '.png')
e = html.escape


def n2(x):  # 1234.5 -> 1.234,50
    return format(x, ',.2f').replace(',', '_').replace('.', ',').replace('_', '.')


def tasa(x):
    return ('%.3f' % x).rstrip('0').rstrip('.').replace('.', ',')


def elegir(titulo, carpeta, tipo):
    import tkinter
    from tkinter import filedialog
    r = tkinter.Tk(); r.withdraw(); r.attributes('-topmost', True)
    f = filedialog.askopenfilename(parent=r, title=titulo, initialdir=carpeta, filetypes=[tipo])
    r.destroy()
    if not f: sys.exit(0)
    return f


def filas(wf, col):
    """Filas con datos de una columna: llegan hasta su fórmula de suma, que a veces bajan a mano (HELIO 03.09: datos hasta la 48)."""
    for r in range(3, 90):
        if re.match(r'=\s*SUM\(\s*\$?%s\$?3\s*:' % col, str(wf['%s%d' % (col, r)].value), re.I):
            return range(3, r)
    return range(3, 46)


def leer_caja(ruta):
    ws = openpyxl.load_workbook(ruta, data_only=True).active
    wf = openpyxl.load_workbook(ruta).active  # con las fórmulas
    es_num = lambda v: isinstance(v, (int, float)) and v
    pedidos, pix = [], []
    for ct, ce, cs in COLS:
        t = ws[ct + '1'].value
        for col, lista in ((cs, pedidos), (ce, pix)):
            for r in filas(wf, col):
                v = ws['%s%d' % (col, r)].value
                if es_num(v): lista.append((round(t, 3) if es_num(t) else 0.0, round(v, 2), ''))
    ayer = ws['F62'].value if es_num(ws['F62'].value) else 0
    final = ws['F65'].value if isinstance(ws['F65'].value, (int, float)) else None
    return pedidos, pix, ayer, final


def correr_motor(caja, zip_, dia, cliente):
    viejo = sys.argv
    sys.argv = [MOTOR, cliente + ' - chat.txt', dia, '--chatpix', zip_, '--real', os.path.abspath(caja),
                '--taxa-ini', 'real', '--sd-ontem', 'real']
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(MOTOR, run_name='__main__')
    finally:
        sys.argv = viejo


def datos_programa(g):
    pedidos = [(round(g['num'](tx), 3), round(bs, 2), 'hora ' + h) for (tx, _), fl in g['bloques'].items() for h, bs in fl]
    fuera = {m.group(1) for a in g['avisos'] for m in [re.match(r'Pix (?:repetido: )?(.+?) (?:= |de otra fecha)', a)] if m}
    # 01-12: cada archivo se lee UNA vez; antes se releía la caché por cada valor × archivo (02.09: 8.401 lecturas, 62 s)
    leido = {n: g['valor_pix'](n) for fl in g['pixb'].values() for n in fl}
    pix = []
    for k, valores in g['PIXB'].items():  # los valores son los que el motor SÍ contó; el archivo es solo para mostrar la foto
        if k not in g['bloques']: continue  # el motor no escribe Pix de un bloque sin pedidos
        quedan = list(g['pixb'].get(k, []))
        for v in valores:
            iguales = [n for n in quedan if leido[n] == v]
            n = next((x for x in iguales if x not in fuera), iguales[0] if iguales else '')
            if n: quedan.remove(n)
            pix.append((round(g['num'](k[0]), 3), round(v, 2), n))
    return pedidos, pix


def cruzar(mios, prog):
    """Devuelve (solo en tu caja, solo en el programa, misma cifra en otra tasa)."""
    quedan = list(prog); sin = []
    for m in mios:
        i = next((i for i, p in enumerate(quedan) if p[:2] == m[:2]), None)
        if i is None: sin.append(m)
        else: quedan.pop(i)
    solo, otra = [], []
    for m in sin:
        i = next((i for i, p in enumerate(quedan) if p[1] == m[1]), None)
        if i is None: solo.append(m)
        else: otra.append((m, quedan.pop(i)))
    return solo, quedan, otra


def informe(caja, zip_, abrir=True):
    nombre = os.path.splitext(os.path.basename(caja))[0]
    m = re.search(r'(\d{1,2})[._ -](\d{1,2})[._ -](20\d\d)', nombre)
    if not m: raise ValueError('El nombre de la caja debe llevar la fecha, por ejemplo «HELIO 21.10.2026.xlsx».')
    dia = '%02d/%02d/%s' % (int(m.group(1)), int(m.group(2)), m.group(3))
    cliente = nombre[:m.start()].strip(' _-') or 'CLIENTE'
    with zipfile.ZipFile(zip_) as z:
        chat = next((n for n in z.namelist() if n.endswith('.txt')), None)
        if not chat: raise ValueError('Ese .zip no trae el chat (.txt). Exporta el chat «con archivos».')
        lineas = z.read(chat).decode('utf-8').replace('‎', '').splitlines()
    corto = '%d/%d/%s, ' % (int(m.group(1)), int(m.group(2)), m.group(3))
    del_dia = [l for l in lineas if l.startswith((corto, dia + ', '))]
    if not del_dia: raise ValueError('Ese chat no tiene mensajes del %s. Revisa que sea el chat correcto y reciente.' % dia)
    # las fotos de PAGAMENTOS no entran en la caja (21.10: 112 omitidas suyas y cuadra exacto)
    omitidas = sum('<Multimedia omitido>' in l and ' - PAGAMENTOS' not in l for l in del_dia)

    print('Leyendo el chat y las fotos del %s... (un día nuevo puede tardar varios minutos)' % dia, flush=True)
    g = correr_motor(caja, zip_, dia, cliente)
    t_ped, t_pix, ayer, final = leer_caja(caja)
    p_ped, p_pix = datos_programa(g)

    carpeta = os.path.join(SALIDA, re.sub(r'[^\w.-]+', '_', '%s_%s' % (cliente, dia.replace('/', '.'))))
    os.makedirs(carpeta, exist_ok=True)

    def foto(n):
        with zipfile.ZipFile(zip_) as z:
            if n not in z.namelist(): return ''
        destino = os.path.join(carpeta, os.path.basename(n))
        with zipfile.ZipFile(zip_) as z, open(destino, 'wb') as f: f.write(z.read(n))
        u = e(os.path.basename(n))
        vista = '<img src="%s">' % u if n.lower().endswith(IMAGEN) else 'abrir PDF'
        return '<a href="%s" target="_blank">%s</a><br><small>%s</small>' % (u, vista, u)

    suma = lambda lista, t: sum(v for tx, v, _ in lista if t is None or tx == t)
    efecto = lambda ped, pix, t: suma(pix, t) * t - suma(ped, t)
    calculado = ayer + sum(efecto(t_ped, t_pix, t) for t in {x[0] for x in t_ped + t_pix})
    tuyo = final if final is not None else calculado
    mio = g['calc_total']
    igual = abs(tuyo - mio) < 0.011
    # Un saldo igual NO basta (segunda lectura de agy, 01-12): diferencias que se compensan o datos faltantes lo esconden
    pegas = []
    if any(any(cruzar(a, b)) for a, b in ((t_ped, p_ped), (t_pix, p_pix))): pegas.append('hay líneas distintas')
    if omitidas: pegas.append('faltan fotos en el chat')
    if any('sin monto legible' in a for a in g['avisos']): pegas.append('hay Pix que no se pudieron leer')
    if any('sin pedidos' in a for a in g['avisos']): pegas.append('hay Pix en un bloque sin pedidos que no se sumaron')
    if len(g['TROZOS']) > 7: pegas.append('hay más de 7 columnas y las últimas no se sumaron')
    if any(t == 0 for t, _, _ in t_ped + t_pix): pegas.append('tu caja tiene una columna con datos y sin tasa en número')
    if final is None: pegas.append('tu caja no trae el saldo final calculado')
    if any('sin archivo en el zip' in a for a in g['avisos']): pegas.append('el chat nombra archivos que no vienen en el .zip')
    cuadra = igual and not pegas

    h = ['<!doctype html><meta charset="utf-8"><title>Comparar %s %s</title>' % (e(cliente), dia),
         '<style>body{font:16px system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 12px;color:#222}'
         'table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:6px 8px;text-align:right;vertical-align:top}'
         'th{background:#f2f2f2}img{max-width:150px;max-height:240px}.v{padding:14px;border-radius:8px;font-size:22px}'
         '.ok{background:#d8f3dc}.mal{background:#ffd9d6}.ojo{background:#fff3bf;padding:10px;border-radius:8px}</style>',
         '<h1>Comparar · %s · %s</h1>' % (e(cliente), dia)]
    if cuadra: h.append('<p class="v ok"><b>El saldo CUADRA:</b> %s</p>' % n2(tuyo))
    elif igual: h.append('<p class="v ojo"><b>El saldo es igual (%s), PERO NO lo des por bueno:</b> %s.</p>' % (n2(tuyo), '; '.join(pegas)))
    else: h.append('<p class="v mal"><b>El saldo NO cuadra.</b><br>Tu caja: %s · Programa: %s · Diferencia (programa − tú): %s</p>'
                   % (n2(tuyo), n2(mio), n2(mio - tuyo)))
    h.append('<p>El programa usó <b>la tasa de la mañana y el saldo de ayer de tu caja</b>; no los calcula solo.</p>')
    tm = g.get('taxa_manana')
    a1_tx = g.get('nueva') if g.get('TAXA_INI') else None
    if tm and a1_tx and abs(g['num'](tm) - g['num'](a1_tx)) > 1e-4:
        h.append('<p class="ojo"><b>Ojo con la tasa de la mañana:</b> en el saludo «Bom dia» del chat dice <b>%s</b>, '
                 'pero tu celda A1 tiene <b>%s</b>. El programa usó A1 (%s); si la mañana fue a %s, por eso pueden salir líneas en «otra tasa».</p>'
                 % (e(tm), e(a1_tx), e(a1_tx), e(tm)))
    if omitidas: h.append('<p class="ojo"><b>Atención: %d fotos o archivos del cliente de ese día no vienen en el chat</b> («Multimedia omitido»). '
                          'Descárgalos en el celular y exporta otra vez.</p>' % omitidas)
    if final is None: h.append('<p class="ojo">Tu Excel no trae el saldo final calculado (F65); lo sumé desde tus columnas.</p>')
    elif abs(calculado - final) > 0.05: h.append('<p class="ojo">Tu saldo final (%s) no sale solo de las columnas que leo (dan %s). '
                                                 'Puede haber un ajuste a mano: revísalo.</p>' % (n2(final), n2(calculado)))

    h.append('<h2>Por tasa</h2><table><tr><th>Tasa</th><th>Pedidos tú / prog.</th><th>Bs tú / prog.</th><th>Pix R$ tú / prog.</th><th>Mueve el saldo</th></tr>')
    for t in sorted({x[0] for x in t_ped + t_pix + p_ped + p_pix}, reverse=True):
        dif = efecto(p_ped, p_pix, t) - efecto(t_ped, t_pix, t)
        h.append('<tr class="%s"><td>%s</td><td>%d / %d</td><td>%s / %s</td><td>%s / %s</td><td>%s</td></tr>' % (
            'ok' if abs(dif) < 0.011 else 'mal', tasa(t), sum(x[0] == t for x in t_ped), sum(x[0] == t for x in p_ped),
            n2(suma(t_ped, t)), n2(suma(p_ped, t)), n2(suma(t_pix, t)), n2(suma(p_pix, t)), n2(dif)))
    h.append('</table>')

    for titulo, unidad, mios, prog in (('Pedidos (Bs)', 'Bs', t_ped, p_ped), ('Pix recibidos (R$)', 'R$', t_pix, p_pix)):
        solo_t, solo_p, otra = cruzar(mios, prog)
        h.append('<h2>%s</h2>' % titulo)
        if not (solo_t or solo_p or otra): h.append('<p>Todo igual (%d líneas).</p>' % len(mios)); continue
        h.append('<table><tr><th>Qué pasa</th><th>%s</th><th>Tasa</th><th>Dónde mirar</th></tr>' % unidad)
        for tx, v, _ in solo_t: h.append('<tr><td>Solo en tu caja</td><td>%s</td><td>%s</td><td></td></tr>' % (n2(v), tasa(tx)))
        for tx, v, ref in solo_p:
            h.append('<tr><td>Solo en el programa</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (n2(v), tasa(tx), foto(ref) if unidad == 'R$' else e(ref)))
        for a, b in otra:
            h.append('<tr><td>En otra tasa</td><td>%s</td><td>tú %s · prog. %s</td><td>%s</td></tr>' % (
                n2(a[1]), tasa(a[0]), tasa(b[0]), foto(b[2]) if unidad == 'R$' else e(b[2])))
        h.append('</table>')

    revisar = []
    for a in dict.fromkeys(g['avisos']):
        if a.startswith('Pix') or a.startswith('Son '):
            archivos = re.findall(r'^Pix (?:repetido: |sin monto legible: )?(.+?\.(?:jpg|jpeg|png|pdf))', a, re.I)
            revisar.append('<tr><td style="text-align:left">%s</td><td>%s</td></tr>' % (e(a), ' '.join(foto(n) for n in archivos[:1])))
    if revisar: h.append('<h2>Por revisar</h2><table><tr><th>Aviso del programa</th><th>Foto</th></tr>%s</table>' % ''.join(revisar))

    ruta = os.path.join(carpeta, 'informe.html')
    with open(ruta, 'w', encoding='utf-8') as f: f.write('\n'.join(h))
    veredicto = 'CUADRA' if cuadra else 'SALDO IGUAL, REVISAR: ' + '; '.join(pegas) if igual else 'NO CUADRA'
    print('Tu saldo %s | programa %s | %s' % (n2(tuyo), n2(mio), veredicto))
    print('Informe:', ruta)
    if abrir: webbrowser.open('file:///' + ruta.replace('\\', '/'))


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    args = [a for a in sys.argv[1:] if a != '--no-abrir']
    try:
        caja = args[0] if args else elegir('1 de 2: elige TU CAJA hecha a mano (Excel)', os.path.join(RON, '_whatsapp_excel'), ('Excel', '*.xlsx'))
        zip_ = args[1] if len(args) > 1 else elegir('2 de 2: elige el CHAT exportado con archivos (.zip)', os.path.join(RON, '_zip_helio'), ('Chat exportado', '*.zip'))
        informe(caja, zip_, '--no-abrir' not in sys.argv)
    except Exception as err:
        if not isinstance(err, ValueError): traceback.print_exc()
        print('\nNO SE PUDO COMPARAR:', err)
        sys.exit(1)
