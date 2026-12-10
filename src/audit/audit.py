import sys, json, itertools, importlib.util
sp=importlib.util.spec_from_file_location('data',sys.argv[1]);d=importlib.util.module_from_spec(sp);sp.loader.exec_module(d)
M=d.M;T=list(d.TAGS);R=list(d.RESP)
fits=lambda m,r,ts:r in m['r'] and all(t in m['h'] for t in ts)
out={}
for r in R:
    for k in (1,2,3):
        for ts in itertools.combinations(T,k):
            main=[i for i,m in M.items() if not m.get('deck') and fits(m,r,ts)]
            allc=[i for i,m in M.items() if fits(m,r,ts)]
            out[f'{r}|{"+".join(ts)}']=(main,allc)
json.dump(out,open(sys.argv[2],'w'))
for k in (1,2,3):
    keys=[x for x in out if x.split('|')[1].count('+')==k-1]
    print(f'{k} tag(s): {len(keys)} combos, empty main {sum(1 for x in keys if not out[x][0])}, empty all decks {sum(1 for x in keys if not out[x][1])}')
