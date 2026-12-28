# SPDX-License-Identifier: Apache-2.0
"""Evaluate the restriction to one fixed plan. All witnesses are checked separately."""
from pathlib import Path
from fractions import Fraction as F
import sys,csv,io,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from interval import ROOT, loss, weights, best, candidates, fmt
from regret import value

def fixed(k,m,L,U,V,W):
    def g(h):
        act=weights(k,m,h)
        l=loss(k,act,L)-V
        r=loss(k,act,U)-W
        lo=best(k,m,h)-((U-h)*V+(h-L)*W)/(U-L)
        assert lo<=max(l,r)
        return l,r,lo
    if g(L)[0]>=g(L)[1]:
        h=L
    elif g(U)[0]<=g(U)[1]:
        h=U
    else:
        a,b=L,U
        for _ in range(53):
            h=(a+b)/2
            left,right,_=g(h)
            if left>=right:b=h
            else:a=h
    l,r,lo=g(h)
    assert max(l,r)-lo < F(1,10**13)
    return lo,max(l,r),m,h
def compute():
    v=ROOT/'checks'
    data=json.loads((v/'bounds.json').read_bytes())
    d=io.StringIO()
    w=csv.writer(d,lineterminator='\n')
    w.writerow(['range','k','m','moment','fixed_regret','random_regret','certified_gap','gap_upper'])
    certificates=[]
    for row in data:
        k=int(row["k"])
        L,U=F(row["L"]),F(row["U"])
        V,W=value(k,L),value(k,U)
        sols=[fixed(k,m,L,U,V,W) for m in candidates(k)]
        lo=min(s[0] for s in sols)
        _,hi,m,h=min(sols,key=lambda z:z[1])
        assert hi-lo < F(1,10**13)
        lb=max(F(),lo-F(row["upper"]))
        ub=hi-F(row["lower"])
        assert 0<=lb<=ub and ub-lb<F(2,10**13)
        w.writerow([row["scenario"],k,m,*map(fmt,[h,hi,F(row["upper"]),lb,ub])])
        certificates.append(dict(range=row['scenario'],k=k,m=m,points=[str(x[3]) for x in sols],lower=str(lo),upper=str(hi)))
    return {'fixed.json':json.dumps(certificates,sort_keys=True,indent=1)+'\n','fixed.csv':d.getvalue()}
if __name__=='__main__':
    assert __debug__
    for file,data in compute().items():
        f=ROOT/'checks'/file
        if sys.argv[1:]==['--write']:
            with f.open('x') as output:output.write(data)
        else:assert len(sys.argv)==1 and data==f.read_text()
    print("All fixed-allocation certificates regenerated.")
