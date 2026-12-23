import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score as ARI
W={"3":63,"6":126,"12":252}
def feats(r,n,cols="both"):
    w=r[-n:]; m=w.mean(0)*252; s=w.std(0,ddof=1)*np.sqrt(252)
    return {"both":np.c_[m,s],"vol":s[:,None],"ret":m[:,None]}[cols]
def run(r,k=3,cols="both",n_init=20,rs=42):
    L={};S={}
    for p,n in W.items():
        Z=StandardScaler().fit_transform(feats(r,n,cols))
        l=KMeans(k,n_init=n_init,random_state=rs).fit_predict(Z); L[p]=l
        S[p]=silhouette_score(Z,l)
    A={f"{a}-{b}":ARI(L[a],L[b]) for a,b in [("3","6"),("3","12"),("6","12")]}
    return L,S,A
G0=[(0.05,0.15),(0.12,0.28),(0.20,0.45)]
def gen(seed,N=60,T=252,G=G0,mkt_sd=0.008,idio=0.85):
    rng=np.random.default_rng(seed); lab=np.repeat([0,1,2],N//3)
    mu=np.array([G[g][0] for g in lab])+rng.normal(0,0.03,N)
    sg=np.array([G[g][1] for g in lab])*np.exp(rng.normal(0,0.12,N))
    mkt=rng.normal(0,mkt_sd,T); beta=rng.uniform(0.6,1.4,N)
    eps=rng.normal(0,1,(T,N))*(sg/np.sqrt(252))*idio
    r=(mu/252-0.5*(sg**2)/252)+beta*mkt[:,None]+eps
    return r,lab,mu,sg
