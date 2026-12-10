# Apply plain-language rewrites: REPL maps a key to new text; the old text is looked up in the
# loaded data and every matching string literal in the source files is replaced (via ast positions).
import ast, sys, importlib.util, os
B = '/tmp/build'
FILES = ['data.py', 'learn.py', 'examples.py', 'quiz.py']

def load():
    ns = {}
    exec(open(f'{B}/learn.py').read(), ns); exec(open(f'{B}/data.py').read(), ns)
    ex = {}; exec(open(f'{B}/examples.py').read(), ex)
    qz = {}; exec(open(f'{B}/quiz.py').read(), qz)
    return ns, ex, qz

def resolve(key, ns, ex, qz):
    p = key.split(':')
    kind = p[0]
    if kind == 'M':
        v = ns['M'][p[1]]
        if p[2] == 'as': return v['as_'][int(p[3])]
        return v[p[2]]
    if kind == 'L':
        v = ns['LEARN'][p[1]]
        if p[2] == 'read': return v['read'][int(p[3])]
        return v[p[2]]
    if kind == 'D':  # D:dec:node:q|why  or D:dec:node:i:label|end  or D:dec:intro|n
        d = ns['DEC'][p[1]]
        if len(p) == 3: return d[p[2]]
        n = d['nodes'][p[2]]
        if p[3] in ('q', 'why'): return n[p[3]]
        a = n['a'][int(p[3])]
        return a[0] if p[4] == 'label' else a[1]['end']
    if kind == 'T':  # T:trapname:field
        for t in ns['TRAPS']:
            if t['n'] == p[1]: return t[p[2]]
        raise KeyError(key)
    if kind == 'E':
        return ex['EXT'][p[1]][p[2]]
    if kind == 'Q':  # Q:index:q  or Q:index:why:opt
        q = qz['QUIZ'][int(p[1])]
        return q['q'] if p[2] == 'q' else q['why'][p[3]]
    if kind == 'R':  # RESP/TAGS labels R:resp:key / R:tag:key
        return (ns['RESP'] if p[1] == 'resp' else ns['TAGS'])[p[2]]
    raise KeyError(key)

def apply(REPL):
    ns, ex, qz = load()
    pairs = {}
    for k, new in REPL.items():
        old = resolve(k, ns, ex, qz)
        if old != new: pairs[old] = new
    found = {o: 0 for o in pairs}
    for f in FILES:
        path = f'{B}/{f}'; src = open(path).read()
        tree = ast.parse(src)
        lines = src.split('\n'); offs = [0]
        for ln in lines: offs.append(offs[-1] + len(ln) + 1)
        edits = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in pairs:
                a = offs[node.lineno - 1] + len(src.split('\n')[node.lineno - 1].encode()[:node.col_offset].decode())
                b = offs[node.end_lineno - 1] + len(src.split('\n')[node.end_lineno - 1].encode()[:node.end_col_offset].decode())
                edits.append((a, b, repr(pairs[node.value]))); found[node.value] += 1
        for a, b, r in sorted(edits, reverse=True):
            src = src[:a] + r + src[b:]
        open(path, 'w').write(src)
    missing = [o for o, c in found.items() if c == 0]
    print('replaced', sum(1 for c in found.values() if c), 'of', len(pairs), 'missing', missing[:5])

if __name__ == '__main__':
    mod = {}; exec(open(sys.argv[1]).read(), mod)
    apply(mod['REPL'])
