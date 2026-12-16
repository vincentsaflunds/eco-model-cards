import json, sys, importlib.util
spec = importlib.util.spec_from_file_location('data', sys.argv[1]); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
M, DEC, TRAPS = d.M, d.DEC, d.TRAPS
import os
base = os.path.dirname(os.path.abspath(sys.argv[1]))
def load(name):
    sp = importlib.util.spec_from_file_location(name, os.path.join(base, name + '.py')); mo = importlib.util.module_from_spec(sp); sp.loader.exec_module(mo); return mo
lr = load('learn'); fg = load('figs'); exm = load('examples'); qz = load('quiz'); exf = load('exfig')
d.SRC.update(lr.SRC) if hasattr(lr, 'SRC') else None
LEARN = lr.LEARN
for k, v in lr.LEARN_FOR.items():
    M[k]['learn'] = v
for k in M: M[k].setdefault('learn', [])
err = []
for k, m in M.items():
    for f in ['n','a','r','h','d','w','use','as_','br','chk','pkg','code','rel','fun','src']:
        if f not in m: err.append((k, 'missing', f))
    for r in m['rel']:
        if r not in M: err.append((k, 'rel', r))
    for r in m['r']:
        if r not in d.RESP: err.append((k, 'resp', r))
    for t in m['h']:
        if t not in d.TAGS: err.append((k, 'tag', t))
    for s in m['src']:
        if s not in d.SRC: err.append((k, 'src', s))
    for h in m['dec']:
        if h not in DEC: err.append((k, 'dec', h))
for k, h in DEC.items():
    for nid, n in h['nodes'].items():
        for lab, a in n['a']:
            if 'next' in a and a['next'] not in h['nodes']: err.append((k, 'next', a['next']))
            for g in a.get('go', []):
                if g not in M: err.append((k, 'go', g))
            if a.get('help') and a['help'] not in DEC: err.append((k, 'help', a['help']))
for t in TRAPS:
    for f in t['fix']:
        if f not in M: err.append((t['n'], 'fix', f))
    if t['help'] and t['help'] not in DEC: err.append((t['n'], 'help', t['help']))
    for k in (t['t'] or '').split():
        if k not in d.TAGS and k not in d.RESP: err.append((t['n'], 't', k))
for k, l in LEARN.items():
    for c in l['cards']:
        if c not in M: err.append((k, 'lcard', c))
    for c in l['src']:
        if c not in d.SRC: err.append((k, 'lsrc', c))
    if l['fig'] and l['fig'] not in fg.FIGS: err.append((k, 'fig', l['fig']))
for k, m in M.items():
    for x in m['learn']:
        if x not in LEARN: err.append((k, 'learn', x))
EXD = json.load(open(os.path.join(base, 'exdata.json')))
def fnum(k, v):
    if isinstance(v, list): v = v[0]
    if k in ('wp', 'rp'):
        return 'p < 0.001' if v < 0.001 else f'p = {v:.2g}' if v < 0.01 else f'p = {v:.2f}'
    if isinstance(v, int) or (isinstance(v, float) and v.is_integer() and abs(v) >= 10): return f'{int(v):,}'
    if abs(v) >= 100: return f'{v:,.0f}'
    if abs(v) >= 10: return f'{v:.1f}'
    return f'{v:.2f}'.rstrip('0').rstrip('.') if abs(v) >= 1 else f'{v:.2g}' if abs(v) < 0.01 else f'{v:.2f}'
EXAMPLES = {}
for k, e in exm.EXT.items():
    if k not in M: err.append((k, 'example card')); continue
    if k not in EXD: err.append((k, 'example data')); continue
    nums = {a: fnum(a, b) for a, b in EXD[k]['nums'].items()}
    try:
        ex = {f: e[f].format(**nums) for f in ('t', 'story', 'take')}
    except KeyError as x:
        err.append((k, 'example placeholder', str(x))); continue
    ex.update(wcode=e['wcode'], rcode=e['rcode'], wl=e.get('wl', 'Tempting'), rl=e.get('rl', 'Better' if e['wcode'] else 'In R'), fig=exf.render(EXD[k]['plot']))
    EXAMPLES[k] = ex
for i, q in enumerate(qz.QUIZ):
    for o in q['opts'] + [q['a']]:
        if o not in M: err.append(('quiz', i, o))
    if set(q['why']) != set(q['opts']) or q['a'] not in q['opts']: err.append(('quiz why/opts', i))
    for c in q['src']:
        if c not in d.SRC: err.append(('quiz src', i, c))
gd = load('guide')
GUIDE = dict(B=gd.B, first=gd.FIRST)
if len(gd.FIRST) != len(DEC['start']['nodes']['a']['a']): err.append(('guide', 'first count'))
for bk, b in gd.B.items():
    keys = []
    for q in b['qs']:
        for k in q['when']:
            if k not in keys: err.append(('guide when', bk, q['k'], k))
        for t in q['tag'].values():
            if t not in d.TAGS: err.append(('guide tag', bk, t))
        keys.append(q['k'])
    if b['resp'] not in d.RESP: err.append(('guide resp', bk))
    for r in b['rules']:
        for k in r['if']:
            if k not in keys: err.append(('guide rule key', bk, k))
        for c in [r['pick']] + [a[0] for a in r['also']]:
            if c not in M: err.append(('guide card', bk, c))
    if b['rules'][-1]['if']: err.append(('guide default rule', bk))
    for k, a in b['alt'].items():
        if k not in keys or a[0] not in M: err.append(('guide alt', bk, k))
    for h in b['more']:
        if h not in DEC: err.append(('guide more', bk, h))
for bk in gd.FIRST:
    if bk not in gd.B: err.append(('guide first', bk))
rbm = load('rbasics')
for k, l in rbm.RB.items():
    for c in l['cards']:
        if c not in M: err.append(('rbasics card', k, c))
    for c in l['learn']:
        if c not in LEARN: err.append(('rbasics learn', k, c))
    for s in l['steps']:
        for f in (s['fig'], s.get('fig2', '')):
            if f and f not in rbm.RFIGS: err.append(('rbasics fig', k, f))
    for q in l['quiz']:
        if not 0 <= q['a'] < len(q['opts']): err.append(('rbasics quiz', k, q['q']))
for c, k in rbm.RB_FOR.items():
    if c not in M or k not in rbm.RB: err.append(('rbasics for', c, k))
COMB = d.COMB
_seen = set()
for t, (c, _) in COMB['addon'].items():
    if t not in d.TAGS or c not in M: err.append(('comb addon', t))
for t, v in COMB['byresp'].items():
    for r, (c, _) in v.items():
        if r not in d.RESP or c not in M: err.append(('comb byresp', t, r))
for g in COMB['groups']:
    for c in g['cards']:
        if c not in M or c in _seen: err.append(('comb group card', c))
        _seen.add(c)
    for t in g['add'] + list(g.get('over', {})):
        if t not in COMB['addon']: err.append(('comb group tag', t))
    for t, (c, _) in g.get('over', {}).items():
        if c not in M: err.append(('comb over', c))
if err: print(err); sys.exit(1)
j = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
data = ('/* Card data, generated from the course extract. Fields: n name, a alias, r response types, h complications handled, d difficulty 1-5,\n'
        '   w one line, use, as_ assumptions, br breaks when, chk checks, pkg, code, rel related ids, fun, src class codes, gk parts that are general knowledge,\n'
        '   dec decision helpers, deck "tool" for the toolbox deck. DEC = decision cards, TRAPS = trap cards. */\n'
        f'const LVL={j(lr.LVL)};\nconst LEARN={j(LEARN)};\nconst FIGS={j(fg.FIGS)};\n'
        f'const EXAMPLES={j(EXAMPLES)};\nconst QUIZ={j(qz.QUIZ)};\n'
        f'const RB={j(rbm.RB)};\nconst RBFIGS={j(rbm.RFIGS)};\nconst RBCSV={j(rbm.CSV)};\nconst RB_FOR={j(rbm.RB_FOR)};\n'
        f'const SRC={j(d.SRC)};\nconst RESP={j(d.RESP)};\nconst TAGS={j(d.TAGS)};\nconst M={j(M)};\nconst DEC={j(DEC)};\nconst TRAPS={j(TRAPS)};\nconst GUIDE={j(GUIDE)};\nconst COMB={j(COMB)};\n')
s = open('template.html').read().replace('/*__DATA__*/', data).replace('/*__APP__*/', open('app.js').read())
open(sys.argv[2], 'w').write(s)
print('ok', len(EXAMPLES), 'examples', len(qz.QUIZ), 'quiz', len(LEARN), 'lessons', len(rbm.RB), 'R basics', len(M), 'cards', sum(1 for m in M.values() if m.get('deck')), 'toolbox', len(DEC), 'decisions', len(TRAPS), 'traps', len(s), 'bytes')
