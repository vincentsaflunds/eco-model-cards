# SVG figures for worked examples (curve, est and bars plots), from exdata.json.
import math, html

COL = {'wrong': '#d64545', 'right': '#138a5e', 'right2': '#2b6cb0', 'right3': '#b7791f'}
DASH = {'wrong': '7 4', 'truth': '2 3', 'band': '3 3'}

def nice_ticks(lo, hi, n=5):
    if hi <= lo:
        hi = lo + 1
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=10 * mag)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 10))
        t += step
    return out

def fmt(v):
    if abs(v) >= 1000:
        return f'{v:,.0f}'
    if v == int(v):
        return str(int(v))
    return f'{v:g}'

def esc(s):
    return html.escape(str(s), quote=True)

def legend(items):
    out = []
    for k, lab in items:
        if not lab:
            continue
        if k == 'obs':
            sw = '<span class="lg" style="background:currentColor;opacity:.35"></span>'
        elif k == 'pts':
            sw = '<span class="lg dot"></span>'
        else:
            c = COL.get(k, 'currentColor')
            st = 'dashed' if k == 'wrong' else 'dotted' if k in ('truth', 'band') else 'solid'
            sw = f'<span class="lg line" style="border-top:3px {st} {c}"></span>'
        out.append(f'<span>{sw}{esc(lab)}</span>')
    return '<div class="exleg">' + ''.join(out) + '</div>'

def curve(p):
    W, H, L, R, T, B = 320, 230, 48, 12, 10, 40
    xs, ys = [], []
    for pt in p.get('pts', []):
        xs.append(pt[0]); ys.append(pt[1])
    for ln in p['lines']:
        for pt in ln['xy']:
            xs.append(pt[0]); ys.append(pt[1])
    hl = p.get('hline')
    hl = [] if hl is None else (hl if isinstance(hl, list) else [hl])
    ys += hl
    x0, x1 = min(xs), max(xs)
    y0, y1 = (p['ylim'] if 'ylim' in p else (min(ys), max(ys)))
    if 'ylim' in p:
        y0 = min(y0, min(ys)); y1 = max(y1, max(ys)) if p['ylim'][1] < max(ys) else p['ylim'][1]
    pad = (y1 - y0) * 0.05 or 1
    y0 -= pad; y1 += pad
    px = lambda x: L + (x - x0) / (x1 - x0) * (W - L - R)
    py = lambda y: T + (1 - (y - y0) / (y1 - y0)) * (H - T - B)
    s = []
    for t in nice_ticks(y0, y1, 4):
        s.append(f'<path d="M{L} {py(t):.1f}H{W-R}" stroke="currentColor" stroke-opacity=".12"/><text x="{L-5}" y="{py(t)+4:.1f}" text-anchor="end" font-size="12" fill="currentColor" fill-opacity=".75">{fmt(t)}</text>')
    for t in nice_ticks(x0, x1, 5):
        lw = len(fmt(t)) * 3.6
        s.append(f'<text x="{min(max(px(t), lw), W - lw - 1):.1f}" y="{H-B+16}" text-anchor="middle" font-size="12" fill="currentColor" fill-opacity=".75">{fmt(t)}</text>')
    for h in hl:
        s.append(f'<path d="M{L} {py(h):.1f}H{W-R}" stroke="currentColor" stroke-opacity=".55" stroke-dasharray="4 3"/>')
    if 'vline' in p:
        s.append(f'<path d="M{px(p["vline"]):.1f} {T}V{H-B}" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="4 3"/>')
    sizes = p.get('size')
    for i, pt in enumerate(p.get('pts', [])):
        r = 2.2 if not sizes else 1.6 + math.sqrt(sizes[i]) * 0.55
        s.append(f'<circle cx="{px(pt[0]):.1f}" cy="{py(pt[1]):.1f}" r="{r:.1f}" fill="currentColor" fill-opacity=".28"/>')
    for ln in p['lines']:
        k = ln['k']; c = COL.get(k, 'currentColor'); w = 3 if k.startswith('right') else 2.4 if k == 'wrong' else 1.8
        op = '.7' if k in ('truth', 'band') else '1'
        d = 'M' + 'L'.join(f'{px(a):.1f} {py(b):.1f}' for a, b in ln['xy'])
        dash = f' stroke-dasharray="{DASH[k]}"' if k in DASH else ''
        s.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="{w}"{dash} stroke-linejoin="round"/>')
    s.append(f'<path d="M{L} {T}V{H-B}H{W-R}" fill="none" stroke="currentColor" stroke-opacity=".5"/>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" font-size="13" fill="currentColor">{esc(p["xlab"])}</text>')
    s.append(f'<text transform="translate(12 {(T+H-B)/2}) rotate(-90)" text-anchor="middle" font-size="13" fill="currentColor">{esc(p["ylab"])}</text>')
    items = ([('pts', 'data')] if p.get('pts') else []) + [(ln['k'], ln['lab']) for ln in p['lines']]
    return f'<svg viewBox="0 0 {W} {H}" class="exfig" role="img" aria-label="{esc(p["ylab"])} against {esc(p["xlab"])}">' + ''.join(s) + '</svg>' + legend(items)

def est(p):
    # HTML layout: label column + track with markers, so labels never sit on the plot
    rows = p['rows']
    vals = [r['est'] for r in rows] + [r[k] for r in rows for k in ('lo', 'hi') if k in r] + [r['t'] for r in rows if 't' in r]
    if p.get('truth') is not None:
        vals.append(p['truth'])
    lg = p.get('log')
    tr = (lambda v: math.log(v)) if lg else (lambda v: v)
    a, b = min(map(tr, vals)), max(map(tr, vals))
    if 'xlim' in p and not lg:
        a, b = min(a, p['xlim'][0]), max(b, p['xlim'][1])
    pad = (b - a) * 0.08 or 0.5
    a -= pad; b += pad
    pc = lambda v: f'{(tr(v) - a) / (b - a) * 100:.2f}%'
    if lg:
        ticks = [t for t in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50) if a <= math.log(t) <= b]
        if len(ticks) < 3:
            ticks = [t for t in (0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4) if a <= math.log(t) <= b]
    else:
        ticks = [t for t in nice_ticks(a, b, 5) if a <= t <= b]
    grid = ''.join(f'<i class="eg" style="left:{pc(t)}"></i>' for t in ticks)
    truth = f'<i class="et" style="left:{pc(p["truth"])}"></i>' if p.get('truth') is not None else ''
    out = []
    for r in rows:
        c = COL.get(r['k'], 'currentColor')
        bar = f'<i class="ebar" style="left:{pc(r["lo"])};width:calc({pc(r["hi"])} - {pc(r["lo"])});background:{c}"></i>' if 'lo' in r else ''
        tmark = f'<i class="et2" style="left:{pc(r["t"])}"></i>' if 't' in r else ''
        shape = 'ed' if r['k'] == 'wrong' else 'ec'
        val = fmt(round(r['est'], 2 if abs(r['est']) < 10 else 1))
        out.append(f'<div class="erow"><span class="elab">{esc(r["lab"])}</span><span class="etrack">{grid}{truth}{bar}{tmark}'
                   f'<i class="{shape}" style="left:{pc(r["est"])};background:{c}" title="{esc(val)}"></i></span></div>')
    axis = ''.join(f'<span style="left:{pc(t)}">{fmt(t)}</span>' for t in ticks)
    out.append(f'<div class="erow eaxis"><span class="elab"></span><span class="etrack etick">{axis}</span></div>')
    out.append(f'<div class="erow"><span class="elab"></span><span class="exl">{esc(p["xlab"])}</span></div>')
    ks = []
    for r in rows:
        if r['k'] not in ks:
            ks.append(r['k'])
    names = {'wrong': 'the tempting analysis', 'right': 'the better model'} if 'right2' not in ks else {'right': 'answer to question 1', 'right2': 'answer to question 2'}
    items = [(k, names.get(k, '')) for k in ks]
    if p.get('truth') is not None or any('t' in r for r in rows):
        items.append(('truth', 'true value (simulation)'))
    return f'<div class="estp" role="img" aria-label="{esc(p["xlab"])}">' + ''.join(out) + '</div>' + legend([(k, l) for k, l in items if k != 'obs'])

def bars(p):
    W, H, L, R, T, B = 320, 220, 44, 8, 10, 40
    L1 = lambda x: x if isinstance(x, list) else [x]   # clean() unboxes one-category plots
    cats = L1(p['cats']); ser = [dict(sr, v=L1(sr['v'])) for sr in p['series']]; n = len(cats); m = len(ser)
    top = max(max(s['v']) for s in ser) * 1.08
    px0 = lambda i: L + i * (W - L - R) / n
    bw = (W - L - R) / n * 0.8 / m
    py = lambda v: T + (1 - v / top) * (H - T - B)
    s = []
    for t in nice_ticks(0, top, 4):
        s.append(f'<path d="M{L} {py(t):.1f}H{W-R}" stroke="currentColor" stroke-opacity=".12"/><text x="{L-5}" y="{py(t)+4:.1f}" text-anchor="end" font-size="12" fill="currentColor" fill-opacity=".75">{fmt(t)}</text>')
    for i, c in enumerate(cats):
        x = px0(i) + (W - L - R) / n * 0.1
        for j, sr in enumerate(ser):
            v = sr['v'][i]; k = sr['k']; y = py(v); h = H - B - y
            if k == 'obs':
                st = 'fill="currentColor" fill-opacity=".3"'
            elif k == 'wrong':
                st = f'fill="none" stroke="{COL["wrong"]}" stroke-width="1.6" stroke-dasharray="3 2"'
            else:
                st = f'fill="{COL.get(k, COL["right"])}" fill-opacity=".85"'
            s.append(f'<rect x="{x + j*bw:.1f}" y="{y:.1f}" width="{bw*0.92:.1f}" height="{max(h, 0):.1f}" {st}/>')
        if n <= 13 or i % 2 == 0:
            s.append(f'<text x="{px0(i) + (W-L-R)/n/2:.1f}" y="{H-B+14}" text-anchor="middle" font-size="12" fill="currentColor" fill-opacity=".75">{esc(c)}</text>')
    s.append(f'<path d="M{L} {T}V{H-B}H{W-R}" fill="none" stroke="currentColor" stroke-opacity=".5"/>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" font-size="13" fill="currentColor">{esc(p["xlab"])}</text>')
    s.append(f'<text transform="translate(11 {(T+H-B)/2}) rotate(-90)" text-anchor="middle" font-size="13" fill="currentColor">{esc(p["ylab"])}</text>')
    return f'<svg viewBox="0 0 {W} {H}" class="exfig" role="img" aria-label="{esc(p["ylab"])} by {esc(p["xlab"])}">' + ''.join(s) + '</svg>' + legend([(sr['k'], sr['lab']) for sr in ser])

def clean(o):
    if isinstance(o, dict):
        if not o: return None
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        if len(o) == 1 and not isinstance(o[0], (list, dict)): return o[0]
        return [clean(v) for v in o]
    return o

def render(p):
    p = clean(p)
    for k in ('xy', 'pts'):
        pass
    return {'curve': curve, 'est': est, 'bars': bars}[p['type']](p)
