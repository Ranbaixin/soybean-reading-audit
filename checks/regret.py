# SPDX-License-Identifier: Apache-2.0
"""Exact upper and lower certificates for randomized minimax regret.
Each action has an affine loss in the common-scale historical moment.
"""
import csv, json, io, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from interval import F, ROOT, best, loss, candidates, choose, weights, fmt, read
def value(k,h):return min(best(k,j,h) for j in candidates(k))
def arm(k,h):
    m=choose(k,h)
    plan=weights(k,m,h)
    intercept=loss(k,plan,F(0))
    slope=loss(k,plan,F(1))-intercept
    assert intercept+h*slope==value(k,h)
    return m,intercept,slope
def compute(k,L,U):
    vl,vu=value(k,L),value(k,U)
    chord=(vu-vl)/(U-L)
    def gap(x):
        return value(k,x)-vl-chord*(x-L)
    left,right=L,U
    for _ in range(50):
        c=(left+right)/2
        if arm(k,c)[2]>=chord:left=c
        else:right=c
    m0,A,B=arm(k,left)
    m1,C,D=arm(k,right)
    assert D<=chord<=B
    p=(chord-D)/(B-D) if B!=D else F(1)
    if B==D:assert A==C
    assert 0<=p<=1
    bound=p*A+(1-p)*C+chord*L-vl
    witness=(left+right)/2
    lb=gap(witness)
    assert 0<=lb<=bound and bound-lb<F(1,10**13)
    return dict(k=k,L=L,U=U,h0=left,h1=right,m0=m0,m1=m1,p=p,point=witness,lower=lb,upper=bound)
def run():
    dest=ROOT/'checks'
    grid=list(csv.DictReader((dest/'interval.csv').open()))
    point=F(read('calibration')[0]['rho'])
    cases=[];out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['range','k','m0','m1','p0','touch','regret_bound','bracket_width','history_regret','risk_minimizer_regret','local_regret','worst_ratio','EE','EW','WW'])
    for r in grid:
        if r['range']=='history':continue
        k=int(r['k'])
        lower,upper=F(r['lo']),F(r['hi'])
        # Keep the exact historical half, even if the printed decimal was shortened.
        if r['range']=='attenuation':lower=point/2
        if r['range']=='sign_unknown':lower=-point/2
        z=compute(k,lower,upper)
        m0,m1=z['m0'],z['m1']
        p=z['p']
        def mix(h):
            return p*loss(k,weights(k,m0,z["h0"]),h)+(1-p)*loss(k,weights(k,m1,z["h1"]),h)
        def regret(x):
            return max(loss(k,weights(k,choose(k,x),x),h)-value(k,h) for h in (lower,upper))
        risks={x["cohort"][5:]:mix(F(x["rho"])) for x in read("evaluation") if x["cohort"].startswith("late_") and x["k"]=="3"}
        cases.append({"scenario":r["range"],**{k:str(v) for k,v in z.items()}})
        w.writerow([r['range'],k,m0,m1,*map(fmt,[
            p,z["point"],z["upper"],z["upper"]-z["lower"],regret(point),regret(F(r["at"])),
            regret(F(0)),max(mix(lower),mix(upper)),risks['EE'],risks['EW'],risks['WW']])])
    return {'regret.csv':out.getvalue(),'bounds.json':json.dumps(cases,indent=1,sort_keys=True)+'\n'}
if __name__=="__main__":
    assert __debug__
    for file,data in run().items():
        q=ROOT/'checks'/file
        if sys.argv[1:]==['--write']:
            with q.open('x') as f:f.write(data)
        else:assert len(sys.argv)==1 and data==q.read_text()
    print("39 rational upper and lower bound pairs certified")
