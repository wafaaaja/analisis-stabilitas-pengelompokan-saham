import numpy as np, pandas as pd, json, matplotlib
from pathlib import Path
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from core import *
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "hasil" / "nyata"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size":9,"font.family":"serif"})
d=pd.read_excel(DATA / "data_return_saham_nyata.xlsx",index_col=0)
names=[c.replace(".JK","") for c in d.columns]; R0=d.values; T,N=R0.shape
def lab(x,cols="both",k=3):
    X={"both":np.c_[x.mean(0)*252,x.std(0,ddof=1)*np.sqrt(252)],"vol":x.std(0,ddof=1)[:,None]*np.sqrt(252),"ret":(x.mean(0)*252)[:,None]}[cols]
    Z=StandardScaler().fit_transform(X); l=KMeans(k,n_init=20,random_state=42).fit_predict(Z); return l,silhouette_score(Z,l),X
def roll(R,step=5):
    rows=[]; ends=list(range(252,T+1,step)); 
    if ends[-1]!=T: ends.append(T)
    for e in ends:
        row={"end":e,"date":str(d.index[e-1].date())}
        for cols in ["both","vol","ret"]:
            L={};S={}
            for p,n in W.items(): L[p],S[p],_=lab(R[e-n:e],cols)
            for p in W: row[f"{cols}_sil_{p}"]=S[p]
            for a,b in [("3","6"),("3","12"),("6","12")]: row[f"{cols}_ari_{a}-{b}"]=ARI(L[a],L[b])
            for p,n in W.items():
                if e-2*n>=0: row[f"{cols}_adj_{p}"]=ARI(lab(R[e-2*n:e-n],cols)[0],L[p])
        rows.append(row)
    return pd.DataFrame(rows)
D=roll(R0); D.to_csv(OUT / "hasil_rolling.csv",index=False)
out={"T":T,"N":N,"jumlah_titik_akhir":len(D)}
def ms(c): s=D[c].dropna(); return [float(s.mean()),float(s.std()),float(s.quantile(.05)),int(len(s))]
for cols in ["both","vol","ret"]:
    out[cols]={"sil":{p:ms(f"{cols}_sil_{p}") for p in W},
      "ari_silang":{k:ms(f"{cols}_ari_{k}") for k in ["3-6","3-12","6-12"]},
      "ari_berdampingan_tanpa_irisan":{p:ms(f"{cols}_adj_{p}") for p in W}}
# titik akhir tanpa irisan (jarak 63 hari) sebagai cek ketergantungan
Dn=roll(R0,63); Dn=Dn[(Dn.end-252)%63==0]
out["titik_tanpa_irisan"]={"jumlah":len(Dn),"both_ari_silang_mean":{k:float(Dn[f"both_ari_{k}"].mean()) for k in ["3-6","3-12","6-12"]},
  "both_sil_mean":{p:float(Dn[f"both_sil_{p}"].mean()) for p in W},"both_adj_mean":{p:float(Dn[f"both_adj_{p}"].dropna().mean()) for p in W}}
# korelasi silhouette vs ARI 3-12 (titik akhir bergulir)
for cols in ["both","vol","ret"]:
    sm=(D[f"{cols}_sil_3"]+D[f"{cols}_sil_12"])/2; out[cols]["spearman_sil_vs_ari3-12"]=float(spearmanr(sm,D[f"{cols}_ari_3-12"])[0])
# snapshot terakhir
snap={}; Ls={}
for p,n in W.items():
    l,s,X=lab(R0[-n:],"both"); Ls[p]=(l,X); snap[p]={"sil":float(s),"ukuran":np.bincount(l,minlength=3).tolist()}
snap["ari"]={f"{a}-{b}":float(ARI(Ls[a][0],Ls[b][0])) for a,b in [("3","6"),("3","12"),("6","12")]}
snap["sil_k"]={p:{k:float(lab(R0[-n:],"both",k)[1]) for k in range(2,7)} for p,n in W.items()}
out["snapshot_terakhir"]=snap
l12=Ls["12"][0]; out["anggota_klaster_12bln"]={int(c):[names[i] for i in np.where(l12==c)[0]] for c in range(3)}
# statistik deskriptif fitur 12 bulan
X12=Ls["12"][1]; out["deskriptif_12bln"]={"ret":[float(X12[:,0].mean()),float(X12[:,0].std())],"vol":[float(X12[:,1].mean()),float(X12[:,1].std())]}
# ketahanan: winsorize ±15%
Dw=roll(np.clip(R0,-.15,.15),step=10)
out["tahan_clip15"]={k:float(Dw[f"both_ari_{k}"].mean()) for k in ["3-6","3-12","6-12"]}
out["tahan_clip15"]["sil"]={p:float(Dw[f"both_sil_{p}"].mean()) for p in W}
# ketahanan: tanpa ADRO
keep=[i for i,n in enumerate(names) if n!="ADRO"]; 
global_N=None
json.dump(out,open(OUT / "ringkasan_nyata.json","w"),indent=1,default=float)
print("selesai")
# ---------- gambar ----------
fig,ax=plt.subplots(1,3,figsize=(7.4,2.9),sharey=True); cm=["#1f77b4","#ff7f0e","#2ca02c"]
for a,(p,n) in zip(ax,W.items()):
    l,X=Ls[p]
    for c in range(3): m=l==c; a.scatter(X[m,0],X[m,1],s=14,color=cm[c],label=f"Klaster {c+1}")
    a.set_title(f"{p} bulan (n = {sorted(np.bincount(l,minlength=3).tolist(),reverse=True)})",fontsize=8); a.set_xlabel("Return tahunan")
ax[0].set_ylabel("Volatilitas tahunan"); h,lb=ax[0].get_legend_handles_labels()
fig.legend(h,lb,loc="lower center",ncol=3,fontsize=7,frameon=False); plt.tight_layout(rect=(0,.07,1,1)); plt.savefig(OUT / "nyata_A_sebaran_klaster.png",dpi=300); plt.close()
cols_=["both_ari_3-6","both_ari_3-12","both_ari_6-12","both_adj_3","both_adj_6"]
lbl=["3–6\n(irisan)","3–12\n(irisan)","6–12\n(irisan)","63 vs 63\nsebelumnya","126 vs 126\nsebelumnya"]
fig,ax=plt.subplots(figsize=(6.4,3.2)); b=ax.boxplot([D[c].dropna() for c in cols_],tick_labels=lbl,patch_artist=True,widths=.55,medianprops=dict(color="k"))
for i,p in enumerate(b["boxes"]): p.set_facecolor("#9a9a9a" if i<3 else "#e0e0e0")
ax.set_ylim(-.1,1); ax.set_ylabel("Adjusted Rand Index"); ax.set_xlabel("Pasangan periode (titik akhir bergulir, data saham IDX)")
plt.tight_layout(); plt.savefig(OUT / "nyata_B_ARI_bergulir.png",dpi=300); plt.close()
x=np.arange(3); w=.26; fk=["both","vol","ret"]
fig,ax=plt.subplots(figsize=(5.6,3.2))
ax.bar(x-w/2-.0,[D[f"{c}_sil_12"].mean() for c in fk],w,label="Silhouette (12 bln)",color="#777")
ax.bar(x+w/2,[D[f"{c}_ari_3-12"].mean() for c in fk],w,label="ARI 3–12 bulan",color="#bbb",edgecolor="#555")
ax.set_xticks(x); ax.set_xticklabels(["Return + volatilitas","Volatilitas saja","Return saja"]); ax.set_ylim(0,1.1); ax.legend(fontsize=7,loc="upper right"); ax.set_ylabel("Rata-rata titik akhir bergulir")
plt.tight_layout(); plt.savefig(OUT / "nyata_C_fitur.png",dpi=300); plt.close()
