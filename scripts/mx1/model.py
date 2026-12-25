"""One additive reading of a run: answer = prompt + row + noise, a prompt's prior centred on its parent (step sd tau, mean step m), a row's on the run's mean.
Gaussian, closed form. post() gives each prompt's posterior mean and covariance from any set of cells."""
import numpy as np
def post(cells, parent, order, s_row=.38, s_e=.33, tau=.08, m=0.0, prior0=(.5,.3)):
    """cells: [(arm,row,score)]; parent: {arm: parent or None}; order: arms, parents first."""
    rows=sorted({q for _,q,_ in cells}); ia={a:i for i,a in enumerate(order)}; ir={q:j for j,q in enumerate(rows)}
    n,k=len(order),len(rows); mu=np.zeros(n); K=np.zeros((n,n))
    for i,a in enumerate(order):
        p=parent.get(a)
        if p in ia and ia[p]<i:
            j=ia[p]; mu[i]=mu[j]+m; K[i,:i]=K[j,:i]; K[:i,i]=K[j,:i]; K[i,i]=K[j,j]+tau**2
        else: mu[i]=prior0[0]; K[i,i]=prior0[1]**2
    # integrate rows out: information of the cells on the prompts, row by row
    P=np.linalg.inv(K); h=P@mu; J=P.copy(); by={}
    for a,q,s in cells: by.setdefault(q,[]).append((ia[a],s))
    ll=-.5*mu@P@mu+.5*np.linalg.slogdet(P)[1]
    for q,l in by.items():
        ix=np.array([i for i,_ in l]); y=np.array([s for _,s in l]); c=len(l)
        W=np.eye(c)/s_e**2-(s_row**2/(s_e**2*(s_e**2+c*s_row**2)))*np.ones((c,c))
        np.add.at(J,(ix[:,None],ix[None,:]),W); np.add.at(h,ix,W@y); ll+=.5*np.linalg.slogdet(W)[1]-.5*y@W@y-.5*c*np.log(2*np.pi)
    V=np.linalg.inv(J); mean=V@h; ll+=.5*h@V@h+.5*np.linalg.slogdet(V)[1]
    return dict(zip(order,mean)),V,ll
