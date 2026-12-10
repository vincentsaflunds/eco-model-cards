import json,sys,itertools
REL={'cont':'re nl cyc sp tm gaps step cens spread obs many zero','pos':'zero re nl cyc sp tm cens spread eff many',
'count':'rv det zero od re nl cyc sp tm trunc eff many step obs','bin':'rv det re nl cyc sp tm po eff many',
'prop':'od re nl cyc sp tm zero many','cat':'re nl sp many','ord':'re nl sp','event':'cens re nl',
'pts':'po sp eff nl','time':'tm gaps step obs nl cyc spread','mark':'det rv sp tm re','move':'tm obs gaps re','comm':'det rv re sp nl od zero many'}
BAD={frozenset(['zero','trunc'])}
def realistic(k):
    out=[]
    for r,ts in REL.items():
        ts=ts.split()
        for c in itertools.combinations(ts,k):
            if any(b<=set(c) for b in BAD): continue
            out.append((r,c))
    return out
if __name__=='__main__':
    o=json.load(open(sys.argv[1]));import importlib.util
    sp=importlib.util.spec_from_file_location('data','/tmp/build/data.py');d=importlib.util.module_from_spec(sp);sp.loader.exec_module(d)
    order=list(d.TAGS)
    for k in (1,2,3):
        combos=realistic(k);emp=[]
        for r,c in combos:
            key=r+'|'+'+'.join(sorted(c,key=order.index))
            if not o[key][1]: emp.append(key)
        print(f'realistic {k}-tag: {len(combos)} combos, empty (all decks) {len(emp)}')
        if k==2 and len(sys.argv)>2: print(' '.join(emp))
