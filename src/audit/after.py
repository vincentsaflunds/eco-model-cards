import sys,json,importlib.util
sys.path.insert(0,'/tmp/audit')
from real import realistic
sp=importlib.util.spec_from_file_location('data','/tmp/build/data.py');d=importlib.util.module_from_spec(sp);sp.loader.exec_module(d)
M=d.M;C=d.COMB;order=list(d.TAGS)
def fits(m,r,ts): return r in m['r'] and all(t in m['h'] for t in ts)
def addons(id,m,r,ts):
    miss=[t for t in ts if t not in m['h']]
    if not miss or m.get('deck'): return None
    g=next((g for g in C['groups'] if id in g['cards']),None)
    if not g: return None
    out=[]
    for t in miss:
        if t not in g['add']: return None
        if t in C['only'] and r not in C['only'][t]: return None
        c,ph=g.get('over',{}).get(t) or C['byresp'].get(t,{}).get(r) or C['addon'][t]
        if c==id: return None
        out.append((t,c))
    return out
before=json.load(open('/tmp/audit/before.json'))
for k in (1,2,3):
    combos=realistic(k);eb=ef=en=0;still=[]
    for r,c in combos:
        key=r+'|'+'+'.join(sorted(c,key=order.index))
        if not before[key][1]: eb+=1
        full=[i for i,m in M.items() if fits(m,r,c)]
        near={i:a for i,m in M.items() if r in m['r'] and not fits(m,r,c) and (a:=addons(i,m,r,c)) and len(a)<=2}
        if not full: ef+=1
        if not full and not near: en+=1; still.append(key)
    print(f'{k} ticks: {len(combos)} realistic combos | empty before {eb} | no full match now {ef} | nothing shown now {en}')
    if k<=2: print('   still empty:',' '.join(still))
for key in ['cont|zero+re','pos|zero+re','count|zero+re','count|od+re','bin|re+sp','prop|od+re']:
    r,ts=key.split('|');ts=ts.split('+')
    full=[i for i,m in M.items() if fits(m,r,ts)]
    near={i:a for i,m in M.items() if r in m['r'] and not fits(m,r,ts) and (a:=addons(i,m,r,ts)) and len(a)<=2}
    print(key,'full',full,'near',{k:v for k,v in near.items() if len(v)==min(map(len,near.values()))} if near else {})
