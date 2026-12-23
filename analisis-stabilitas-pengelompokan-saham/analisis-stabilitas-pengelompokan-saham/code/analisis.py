import numpy as np, pandas as pd, json, time
from pathlib import Path
from core import *

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "hasil" / "simulasi"
OUT.mkdir(parents=True, exist_ok=True)
t0=time.time(); out={}
PAIRS=["3-6","3-12","6-12"]
# ---------- A. replikasi dasar: simpan semua ----------
rows=[]
for s in range(200):
    r,lab,mu,sg=gen(1000+s); L,S,A=run(r)
    row={"seed":1000+s}
    row.update({f"sil_{p}":S[p] for p in W}); row.update({f"ari_{k}":v for k,v in A.items()})
    row.update({f"truth_{p}":ARI(lab,L[p]) for p in W})
    row.update({f"minsize_{p}":int(np.bincount(L[p],minlength=3).min()) for p in W})
    # baseline tanpa irisan: 63 vs 63 sebelumnya; 126 vs 126 sebelumnya
    def lab_of(x): return KMeans(3,n_init=20,random_state=42).fit_predict(StandardScaler().fit_transform(
        np.c_[x.mean(0)*252,x.std(0,ddof=1)*np.sqrt(252)]))
    row["ari_noover_63"]=ARI(lab_of(r[-126:-63]),lab_of(r[-63:]))
    row["ari_noover_126"]=ARI(lab_of(r[:126]),lab_of(r[126:]))
    rows.append(row)
D=pd.DataFrame(rows); D.to_csv(OUT / "hasil_replikasi_200.csv",index=False)
# korelasi Silhouette-ARI (silhouette rata2 pasangan vs ARI pasangan)
cor={}
for k in PAIRS:
    a,b=k.split("-"); sm=(D[f"sil_{a}"]+D[f"sil_{b}"])/2
    from scipy.stats import spearmanr,pearsonr
    cor[k]={"pearson":pearsonr(sm,D[f"ari_{k}"])[0],"spearman":spearmanr(sm,D[f"ari_{k}"])[0]}
    q=sm.quantile([1/3,2/3]).values
    cor[k]["ARI_silhouette_rendah"]=D.loc[sm<=q[0],f"ari_{k}"].mean()
    cor[k]["ARI_silhouette_tinggi"]=D.loc[sm>=q[1],f"ari_{k}"].mean()
    cor[k]["sil_tinggi_min"]=float(q[1])
out["korelasi"]=cor
out["truth_rata2"]={p:[D[f"truth_{p}"].mean(),D[f"truth_{p}"].std()] for p in W}
out["silhouette"]={p:[D[f"sil_{p}"].mean(),D[f"sil_{p}"].std(),D[f"sil_{p}"].quantile(.05),D[f"sil_{p}"].quantile(.95)] for p in W}
out["ari_overlap"]={k:[D[f"ari_{k}"].mean(),D[f"ari_{k}"].std()] for k in PAIRS}
out["ari_noover"]={"63 vs 63":[D.ari_noover_63.mean(),D.ari_noover_63.std()],"126 vs 126":[D.ari_noover_126.mean(),D.ari_noover_126.std()]}
out["pencilan"]={p:{"min<=3":float((D[f"minsize_{p}"]<=3).mean()),"min<=5":float((D[f"minsize_{p}"]<=5).mean()),"median_min":float(D[f"minsize_{p}"].median())} for p in W}
# beda rata2 silhouette 12 vs 3 (berpasangan)
d=D.sil_12-D.sil_3; out["sil_12_minus_3"]=[d.mean(),d.std()/np.sqrt(200)]
# ---------- B. batas atas: T panjang (20 tahun) ----------
ub=[]
for s in range(100):
    r,lab,_,_=gen(1000+s,T=5040); X=feats(r,5040)
    l=KMeans(3,n_init=20,random_state=42).fit_predict(StandardScaler().fit_transform(X))
    ub.append(ARI(lab,l))
out["batas_atas_T5040_truth"]=[float(np.mean(ub)),float(np.std(ub))]
# ---------- C. skenario DGP + fitur ----------
G_big=[(0.05,0.15),(0.20,0.28),(0.35,0.45)]
sc={"dasar":dict(),"pemisahan_return_besar":dict(G=G_big),"N=120":dict(N=120),
    "derau_idio_rendah(0.5)":dict(idio=0.5),"faktor_pasar_kuat(0.016)":dict(mkt_sd=0.016)}
res=[]
for name,kw in sc.items():
    for cols in ["both","vol","ret"]:
        if name!="dasar" and cols=="ret": continue
        Sl=[];Al=[];Tl=[]
        for s in range(200):
            r,lab,_,_=gen(1000+s,**kw); L,S,A=run(r,cols=cols)
            Sl.append([S[p] for p in W]); Al.append([A[k] for k in PAIRS]); Tl.append([ARI(lab,L[p]) for p in W])
        Sl,Al,Tl=map(np.array,(Sl,Al,Tl))
        res.append(dict(skenario=name,fitur=cols,**{f"sil_{p}":Sl[:,i].mean() for i,p in enumerate(W)},
          **{f"ari_{k}":Al[:,i].mean() for i,k in enumerate(PAIRS)},**{f"truth_{p}":Tl[:,i].mean() for i,p in enumerate(W)}))
SC=pd.DataFrame(res); SC.to_csv(OUT / "hasil_skenario.csv",index=False)
# ---------- D. inisialisasi ----------
f = DATA / "data_return_saham_simulasi.xlsx"
r0=pd.read_excel(f,sheet_name='return_harian',index_col=0).values
def lab1(n,rs,ni): 
    return KMeans(3,n_init=ni,random_state=rs).fit_predict(StandardScaler().fit_transform(feats(r0,n)))
a1=[ARI(lab1(63,s,1),lab1(252,s,1)) for s in range(30)]
out["init_utama_n1"]=[float(np.mean(a1)),float(np.min(a1)),float(np.max(a1))]
# replikasi: n_init=1 (rs=0) vs n_init=20, ARI 3-12 dan selisih partisi
x1=[];x20=[]
for s in range(200):
    r,_,_,_=gen(1000+s)
    x1.append(ARI(KMeans(3,n_init=1,random_state=0).fit_predict(StandardScaler().fit_transform(feats(r,63))),
                  KMeans(3,n_init=1,random_state=0).fit_predict(StandardScaler().fit_transform(feats(r,252)))))
out["init_replikasi_3-12"]={"n_init=1":[float(np.mean(x1)),float(np.std(x1))],"n_init=20":[D['ari_3-12'].mean(),D['ari_3-12'].std()]}
# ---------- E. efek log-drift & vol terealisasi per kelompok (data utama) ----------
mu_eff=[mu-sg0**2/2 for mu,sg0 in G0]; out["drift_log_efektif"]=mu_eff
X=feats(r0,252); labm=pd.read_excel(f,sheet_name='kelompok_laten')['kelompok_laten'].values-1
out["vol_terealisasi_per_kelompok"]=[float(X[labm==g,1].mean()) for g in range(3)]
out["ret_terestimasi_per_kelompok"]=[float(X[labm==g,0].mean()) for g in range(3)]
out["waktu_s"]=time.time()-t0
json.dump(out,open(OUT / "ringkasan_simulasi.json","w"),indent=1,default=float)
print(json.dumps(out,indent=1,default=float)); print(SC.round(3).to_string())
