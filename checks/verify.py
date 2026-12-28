# SPDX-License-Identifier: Apache-2.0
"""Verify the rounded tables and exact regret bounds using only the Python standard library.
Neither the optimizer nor the coefficient generators are imported here.
"""
import csv,json,itertools
from pathlib import Path
from fractions import Fraction as Q
root=Path(__file__).resolve().parents[1]
assert __debug__
def data(path):
    with (root/path).open() as f:return list(csv.DictReader(f))
def table(name,folder="analysis"):return data(folder+"/"+name+".csv")
def close(x,y,tol=2e-10):assert abs(float(x)-float(y))<tol,(x,y)
def optimum(k,n,m,r,h):
    # Two-by-two inverse using any overlap r. The original error has coefficient -1 at the target.
    x=h*h
    f=r/(1-x)
    u=n+f*x
    v=m+1+f*x
    w=-h*f
    return Q(k,k+1)*(1-x+(v+2*h*w+x*u)/(u*v-w*w))
def best_class(k,m,h):
    if not m:return Q(1)
    return optimum(k,k-m-1,m,m,h)
def oracle(k,h):
    return min(best_class(k,m,h) for m in range((k-1)//2+1))
def explicit(k,m,h,t):
    # Evaluate the action at moment t, constructing weights from equality multipliers.
    if not m:return Q(1)
    n=k-1-m
    g=m/(1-h*h)
    u=n+g*h*h
    v=m+1+g*h*h
    w=-h*g
    q=u*v-w*w
    al,be=(v+w*h)/q,(-w-h*u)/q
    donor=be+h
    lp=(al-h*be)/(1-h*h)
    dp=(be-h*al)/(1-h*h)
    assert (n-m)*al+m*lp==1 and m*dp+donor==0
    total=1+donor**2-2*t*donor+(n-m)*al**2+m*(lp**2+dp**2+2*t*lp*dp)
    return total*Q(k,k+1)
def verify_all():
    plans=json.loads((root/'checks/bounds.json').read_bytes())
    fixed=json.loads((root/'checks/fixed.json').read_bytes())
    ib=table('interval','checks')
    re=table('regret','checks')
    fx=table('fixed','checks')
    assert len(ib)==52 and len(plans)==len(fixed)==len(re)==len(fx)==39
    low=min(Q(q['minimum_h']) for q in table('refit'))
    high=max(Q(q['maximum_h']) for q in table('refit'))
    start=Q(table('calibration')[0]['rho'])
    windows={'omissions':low,'attenuation':start/2,'sign_unknown':-start/2}
    eval_h={r['cohort'][5:]:Q(r['rho']) for r in table('evaluation') if r['k']=='3' and r['cohort'].startswith('late_')}
    for r in ib:
        L=windows.get(r['range'],start)
        U=high if r['range']!='history' else start
        h=max(Q(),L)
        close(L,r['lo']);close(U,r['hi']);close(h,r['at'])
        m,k=int(r['matched_peers']),int(r['k'])
        a=lambda t:explicit(k,m,h,t)
        assert oracle(k,h)==a(h)==max(a(L),a(U))
        close(a(h),r['worst_ratio'])
        for s,y in eval_h.items():close(a(y),r[s])
    strict=0
    count=0
    seen=set()
    for cert,det,r,s in zip(plans,fixed,re,fx,strict=True):
        k=int(cert['k'])
        name=cert['scenario']
        assert k==det['k']==int(r['k'])==int(s['k']) and name==r['range']==s['range']==det['range']
        assert (k,name) not in seen
        seen.add((k,name))
        L,U=Q(cert['L']),Q(cert['U'])
        assert L==windows[name] and U==high
        a,b,p,x=map(Q,[cert['h0'],cert['h1'],cert['p'],cert['point']])
        u,v=int(cert['m0']),int(cert['m1'])
        assert 0<=p<=1 and L<=a<=x<=b<=U
        assert 0<=u<=(k-1)//2 and 0<=v<=(k-1)//2
        def mix(t):return p*explicit(k,u,a,t)+(1-p)*explicit(k,v,b,t)
        X,Y=oracle(k,L),oracle(k,U)
        def line(t):return X+(Y-X)*(t-L)/(U-L)
        reg=max(mix(L)-X,mix(U)-Y)
        lb=oracle(k,x)-line(x)
        assert reg==Q(cert["upper"]) and lb==Q(cert["lower"])
        assert 0<=reg-lb<Q(1,10**13)
        close(reg,r['regret_bound']);close(reg-lb,r['bracket_width'])
        close(r['worst_ratio'],max(mix(L),mix(U)))
        assert [u,v]==[int(r['m0']),int(r['m1'])]
        close(r['p0'],p);close(r['touch'],x)
        for tag,t in eval_h.items():close(mix(t),r[tag])
        for z,role in [(start,'history_regret'),(max(L,Q()),'risk_minimizer_regret'),(Q(),'local_regret')]:
            m=min(range((k-1)//2+1),key=lambda i:best_class(k,i,z))
            close(max(explicit(k,m,z,L)-X,explicit(k,m,z,U)-Y),r[role])
        pts=list(map(Q,det['points']))
        assert len(pts)==1+(k-1)//2 and all(L<=y<=U for y in pts)
        lower=[1-line(pts[0])]
        for m in range(1,k-1):
            n=k-1-m
            t=pts[min(n,m)]
            for overlap in range(0,min(n,m)+1):
                lo=optimum(k,n,m,overlap,t)-line(t)
                assert lo>=best_class(k,min(n,m),t)-line(t)
                lower.append(lo)
                count+=1
        d=det['m']
        assert 0<=d<len(pts) and d==int(s['m'])
        fix=max(explicit(k,d,pts[d],L)-X,explicit(k,d,pts[d],U)-Y)
        assert fix==Q(det['upper']) and min(lower)==Q(det['lower'])
        assert 0<=fix-min(lower)<Q(1,10**13)
        close(s['fixed_regret'],fix);close(s['random_regret'],reg);close(s['moment'],pts[d])
        close(s['certified_gap'],max(Q(),min(lower)-reg));close(s['gap_upper'],fix-lb)
        strict+=min(lower)>reg
    assert seen==set(itertools.product(range(3,16),windows))
    print(count,'overlap patterns checked against direct matrix inverses.',strict,'strict randomization certificates.')
def archive():
    cal=table('calibration')
    test=table('evaluation')
    assert len(test)==24 and len(cal)==4
    actual=dict()
    for g in test:
        k=int(g['k'])
        p,=[r for r in cal if r['k']==g['k']]
        h=Q(g['rho']);m=int(p['m'])
        mix=explicit(k,m,Q(p['rho']),h)
        close(mix,g['mixed_ratio'])
        close(oracle(k,h),g['hindsight_ratio'])
        act=mix if p['select']=='mixed' else Q(1)
        close(act,g['policy_ratio'])
        actual[g['cohort'],k]=mix
    assert round(100*(float(actual['late_EE',3])-1),2)==38.17 and round(100*(float(actual['late_EE',15])-1),2)==-4.42
    assert len(table('years'))==56 and len(table('support'))==6
    assert [int(r['omissions']) for r in table("refit") if r["k"]=="15" and r["test"]=="EE"]==[16,36]
    assert sum(int(r["losses"]) for r in table("cross-deletion") if r["k"]=="9")==5
    print("All 24 fixed-budget comparisons agree.")
if __name__=='__main__':
    archive();verify_all()
    print("All aggregate checks passed.")
