import random, math
W, H = 300, 160
def svg(body, w=W, h=H, label=''):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" class="fig">{body}</svg>'
def axes(x0, y0, w, h, title, zero=None):
    s = f'<path d="M{x0} {y0}V{y0+h}H{x0+w}" fill="none" stroke="currentColor" stroke-opacity=".5"/>'
    if zero is not None:
        s += f'<path d="M{x0} {zero}H{x0+w}" stroke="currentColor" stroke-dasharray="3 3" stroke-opacity=".5"/>'
    s += f'<text x="{x0+w/2}" y="{y0+h+16}" text-anchor="middle" font-size="12" fill="currentColor">{title}</text>'
    return s
def dots(pts, col='var(--dec2)'):
    return ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{col}" fill-opacity=".8"/>' for x, y in pts)

def resid():
    random.seed(4); b = ''
    panels = [('Good: no pattern', lambda u: random.gauss(0, 9)),
              ('Funnel', lambda u: random.gauss(0, 2 + 17 * u)),
              ('Curve', lambda u: 32 * (u - .5) ** 2 * 4 - 12 + random.gauss(0, 5))]
    for i, (t, f) in enumerate(panels):
        x0 = 8 + i * 98; pts = []
        for _ in range(45):
            u = random.random(); pts.append((x0 + 4 + u * 80, 62 + max(-46, min(46, f(u)))))
        b += axes(x0, 10, 88, 110, t, zero=62) + dots(pts)
    b += '<text x="2" y="8" font-size="11" fill="currentColor" fill-opacity=".7">residual ↕   fitted value →</text>'
    return svg(b, 300, 145, 'Three residual plots: no pattern, funnel, curve')

def qq():
    random.seed(2); b = ''
    for i, (t, skew) in enumerate([('On the line: normal-ish', 0), ('Bends away: skewed', 1)]):
        x0 = 15 + i * 145; b += axes(x0, 10, 125, 110, t)
        b += f'<path d="M{x0+5} {115}L{x0+120} {15}" stroke="currentColor" stroke-opacity=".5"/>'
        pts = []
        for k in range(25):
            u = (k + .5) / 25; x = x0 + 5 + u * 115; base = 115 - u * 100
            y = base + (random.gauss(0, 2.5) if not skew else (-60 * max(0, u - .7) ** 1.5 * 6 - 30 * (0.3 - u if u < .3 else 0)))
            pts.append((x, y))
        b += dots(pts)
    return svg(b, 300, 140, 'Two Q-Q plots')

def pval():
    b = axes(10, 10, 280, 110, 'test statistic if H0 were true')
    xs = [10 + i * 2.8 for i in range(101)]
    ys = [120 - 100 * math.exp(-0.5 * ((i - 50) / 15) ** 2) for i in range(101)]
    path = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in zip(xs, ys))
    tail_r = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in list(zip(xs, ys))[78:]) + ' L290 120 L228.4 120Z'
    tail_l = 'M10 120 L' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in list(zip(xs, ys))[:23]) + ' L71.6 120Z'
    b += f'<path d="{tail_r}" fill="var(--acc)" fill-opacity=".55"/><path d="{tail_l}" fill="var(--acc)" fill-opacity=".55"/>'
    b += f'<path d="{path}" fill="none" stroke="var(--dec2)" stroke-width="2.5"/>'
    b += '<path d="M228 120V40" stroke="currentColor" stroke-width="2"/><text x="232" y="38" font-size="12" fill="currentColor">your t</text>'
    b += '<text x="14" y="22" font-size="12" fill="currentColor">p-value = orange area</text>'
    return svg(b, 300, 145, 'Bell curve with shaded tails: the p-value')

def ci():
    b = '<path d="M150 8V128" stroke="currentColor" stroke-dasharray="3 3" stroke-opacity=".6"/><text x="150" y="142" text-anchor="middle" font-size="12" fill="currentColor">0 = no effect</text>'
    rows = [(190, 260, 'Clear and big'), (110, 210, 'Unclear: crosses 0'), (154, 160, 'Clear but tiny')]
    for i, (lo, hi, t) in enumerate(rows):
        y = 25 + i * 38; m = (lo + hi) / 2
        b += f'<path d="M{lo} {y}H{hi}" stroke="var(--dec2)" stroke-width="3"/><circle cx="{m}" cy="{y}" r="5" fill="var(--dec2)"/>'
        b += f'<text x="8" y="{y+4}" font-size="12" fill="currentColor">{t}</text>'
    return svg(b, 300, 150, 'Three confidence intervals compared with zero')

def acf():
    b = ''
    for j, (t, f) in enumerate([('Before: bars decay slowly', lambda k: 0.75 ** k), ('After AR1: inside bounds', lambda k: [1, .08, -.05, .06, -.03, .04, -.06, .02, .05, -.04][k])]):
        x0 = 12 + j * 148; b += axes(x0, 10, 132, 110, t, zero=100)
        b += f'<path d="M{x0} 88H{x0+132}M{x0} 112H{x0+132}" stroke="var(--acc)" stroke-dasharray="4 3"/>'
        for k in range(10):
            v = f(k); x = x0 + 8 + k * 12.5
            b += f'<path d="M{x} 100V{100 - v * 85:.1f}" stroke="var(--dec2)" stroke-width="4"/>'
    return svg(b, 300, 145, 'Two autocorrelation plots')

def hist():
    random.seed(7); vals = [random.lognormvariate(0, .6) for _ in range(400)]
    bins = [0] * 16
    for v in vals:
        i = min(15, int(v / 0.3)); bins[i] += 1
    mx = max(bins); b = axes(15, 10, 270, 110, 'body mass →')
    for i, c in enumerate(bins):
        h = c / mx * 100; b += f'<rect x="{18 + i*16.5}" y="{120-h:.1f}" width="14" height="{h:.1f}" fill="var(--dec2)" fill-opacity=".75"/>'
    b += '<text x="200" y="40" font-size="12" fill="currentColor">long right tail</text>'
    return svg(b, 300, 140, 'A right-skewed histogram')

FIGS = {'resid': resid(), 'qq': qq(), 'pval': pval(), 'ci': ci(), 'acf': acf(), 'hist': hist()}
