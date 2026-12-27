"""Structural audit for two geographic data sources and the same rebuild."""
import csv
from pathlib import Path
import sys
import numpy as np
from phase3n.study import geometry, graph, load, FLAGS
from phase3q.study import scenarios
from phase3q.policies import bits, singles, flood_factory
from phase3r.transfer import counties
from .boundary import encode,inspect

ROOT = Path(__file__).parent


def save(file,header,rows):
    with (ROOT/file).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def evaluate(areas,names):
    out = []
    ledger = []
    seen = set()
    previous = None
    for county,mode,draw,d,keep,_,_,states,u,_ in scenarios(areas):
        if county!=previous:
            x,_,rim = geometry(np.array([r[1] for r in areas[county]]))
            adj = encode(graph(x,d,3))
            targets = bits(rim)
            previous = county
        ids = np.flatnonzero(keep).tolist()
        h = graph(x[keep],d[keep][:,keep],3)
        fresh = flood_factory(h,[i for i,j in enumerate(ids) if j in rim])
        for label,(p,q) in zip(names,states,strict=True):
            if not q:
                continue
            live = bits(i for i,j in enumerate(ids) if p & (1<<j))
            guess = bits(ids[v.bit_length()-1] for v in singles(fresh(live)))
            a,c,w,kind = inspect(adj,targets,p,u,q,guess)
            assert kind!='higher' or w is not None
            key = county,u,label
            out.append((county,mode,int(key not in seen),int(a>0),int(w is not None),
                        int(kind=='pair'),int(kind=='higher')))
            seen.add(key)
            if w is not None or kind!='ok':
                ledger.append([county,mode,draw,label,hex(u),kind,hex(w) if w is not None else ''])
    return out,ledger


def main(folder):
    with (ROOT.parent/'phase4a/conflicts.csv').open() as f:
        expected = {(r['county'],r['mask'],int(r['draw']),r['schedule']):r['kind']
                    for r in csv.DictReader(f)}
    result = []
    diagnostics = []
    for region,areas,names in [('Kenya',load(folder),FLAGS),
                               ('NC',{'NC':counties(folder)},['BIR74','BIR79'])]:
        out,ledger = evaluate(areas,names)
        if region=='Kenya':
            assert {tuple(r[:4]):r[5] for r in ledger if r[5]!='ok'}==expected
            assert len(out)==35051
        diagnostics.extend(ledger)
        for name in sorted(areas):
            for mode in ('random','cluster'):
                rows = [r for r in out if r[:2]==(name,mode)]
                result.append([region,name,mode,len(rows),*[sum(r[i] for r in rows) for i in range(3,7)]])
        for mode in ('random','cluster','distinct'):
            rows = [r for r in out if (r[2] if mode=='distinct' else r[1]==mode)]
            print(region,mode,len(rows),*[sum(r[i] for r in rows) for i in range(3,7)])
    save('regions.csv','region area mask fields ambiguous structural pair higher',result)
    save('witnesses.csv','area mask draw label hidden_bits rebuild structural_yes',diagnostics)


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
