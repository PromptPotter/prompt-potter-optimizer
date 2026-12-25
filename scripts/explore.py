from common import *
from collections import Counter
for g,ex in (("public new",PUB[:3]),("p_old",PUB[3:]),("house",C.HOUSE),("g",C.HIDDEN)):
    T=table(ex); print(g,len(T), 'noise sd/pair row',np.sqrt(np.mean([2*r['s2'] for r in T])).round(3), 'depth share',np.mean([r['depth'].mean()/r['nrow'] for r in T]).round(3))
    print(' cut arms',np.mean(np.concatenate([r['depth']<r['nrow'] for r in T])).round(2),' rows',Counter(int(r['nrow']) for r in T).most_common(5))
    for t in range(1,6):
        R=[r for r in T if r['t']==t]
        if len(R)<8: continue
        # marginal ML of m,tb,tw
        def nll(p):
            m,lb,lw=p; s=0
            for r in R:
                k=len(r['d']); S=r['V']*r['s2']+np.exp(2*lb)+np.eye(k)*np.exp(2*lw); x=r['d']-m
                s+=.5*np.linalg.slogdet(S)[1]+.5*x@np.linalg.solve(S,x)
            return s
        p,_=nm(nll,[0,-3,-3]); print(f"  round {t}: n {len(R)} mean {100*p[0]:+.1f} sd round {100*np.exp(p[1]):.1f} sd arm {100*np.exp(p[2]):.1f}  best raw {100*np.mean([r['d'][r['depth']==r['nrow']].max() if (r['depth']==r['nrow']).any() else np.nan for r in R if (r['depth']==r['nrow']).any()]):+.1f}")
for e in PUB+OWN:
    L=C.load(e); nr=len({(r['campaign'])for r in L['runs']})
    ans=[c for c in L['cells'] if c['role']!='bench']; 
    paid=sum(float(c['usd'] or 0) for c in ans if c['cached']=='0'); allc=sum(float(c['usd'] or 0) for c in ans)
    opt=sum(float(c['usd']) for c in L['calls'])
    print(e,'runs',nr,'answers/run',round(len(ans)/nr),'cents answers',round(100*paid/nr,3),'all',round(100*allc/nr,3),'opt',round(100*opt/nr,3),'cent/answer',round(1e4*allc/len(ans),2),'e-2; opt c/round',round(100*opt/max(1,len({(c['cycle'],c['round']) for c in L['calls']})),4), Counter(r['solver_model'].split('/')[-1] for r in L['runs']).most_common(3))
