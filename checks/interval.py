# SPDX-License-Identifier: Apache-2.0
"""Post hoc interval decisions from dimensionless calibration summaries.
Only the stated finite decimal inputs enter the rational calculations.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import csv, io, sys
ROOT=Path(__file__).resolve().parents[1]
assert __debug__
def read(name):
    with (ROOT/'analysis'/(name+'.csv')).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def candidates(k):
    return range((k-1)//2+1)
def weights(k,m,h):
    n=k-m-1
    if m==0:return [(1,F(1,k),0)]*k+[(0,-1,0)]
    b=h*m*(n+1)/(n*(m+1)-h*h*(n-m))
    u=(1-h*b)/n
    a=u+h*b/m
    return [(1,u,0)]*(n-m)+[(2,a,-b/m)]*m+[(1,-1,b)]
def loss(k,plan,h):
    assert sum(x for x,_,_ in plan)==k
    assert sum(v for _,v,_ in plan)==sum(v for _,_,v in plan)==0
    return sum(l*l+d*d+2*h*l*d for _,l,d in plan)*k/(k+1)
def best(k,m,h):
    if m==0:return F(1)
    x=h*h
    return F(k,k+1)*(1-x)/(1-(1-x)/(k-m)-x/(m+1))
def choose(k,h):
    # Local wins at the entry threshold. A tie within mixed actions uses fewer donor reads.
    x=h*h
    if (k*k+3)*x<=4:return 0
    m=1
    while m+1 in candidates(k) and (m+1)*(m+2)*(1-x)<(k-m)*(k-m-1)*x:
        m+=1
    return m
def decision(k,a,b):
    assert -1<a<=b<1
    h=min(max(a,F(0)),b)
    m=choose(k,h)
    plan=weights(k,m,h)
    v=best(k,m,h)
    assert v==min(best(k,j,h) for j in candidates(k))
    assert v==loss(k,plan,h)==max(loss(k,plan,a),loss(k,plan,b))
    return m,h,v,plan
def fmt(x):
    return format(float(x),'.12g')
def evaluate():
    test=[r for r in read('evaluation') if r['cohort'].startswith('late_') and r['k']=='3']
    calib=read('calibration')
    logs=read('refit')
    high=max(F(r['maximum_h']) for r in logs)
    low=min(F(r['minimum_h']) for r in logs)
    start=F(calib[0]['rho'])
    assert low<start<high
    scenarios=[
        ('history',start,start),
        ('omissions',low,high),
        ('attenuation',start/2,high),
        ('sign_unknown',-start/2,high)]
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['range','k','lo','hi','at','matched_peers','worst_ratio','EE','EW','WW'])
    for label,a,b in scenarios:
        for k in range(3,16):
            m,h,val,plan=decision(k,a,b)
            gains={r['cohort'][5:]:loss(k,plan,F(r['rho'])) for r in test}
            w.writerow([label,k,fmt(a),fmt(b),fmt(h),m,fmt(val),*(fmt(gains[r]) for r in ['EE','EW','WW'])])
    return f.getvalue()
def test():
    n=0
    for k in range(3,65):
        for i in range(-25,26):
            h=F(i,26)
            risks=[best(k,j,h) for j in candidates(k)]
            m=choose(k,h)
            assert m==risks.index(min(risks))
            assert loss(k,weights(k,m,h),h)==risks[m]
            n+=1
    for k in (3,4,7,9,15,30):
        for i,j in product(range(-8,9),repeat=2):
            if i<=j:decision(k,F(i,9),F(j,9))
    print(n,'allocations and 918 intervals agree with exact arithmetic')
if __name__=='__main__':
    test()
    raw=evaluate().encode()
    out=ROOT/'checks/interval.csv'
    if sys.argv[1:]==['--write']:
        with out.open('xb') as f:f.write(raw)
    else:
        assert len(sys.argv)==1 and raw==out.read_bytes()
    print('52 interval decisions verified')
