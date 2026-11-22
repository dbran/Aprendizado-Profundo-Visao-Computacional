import pickle, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score, confusion_matrix

H = pickle.load(open("resultados/3f_historicos_10.pkl","rb"))
P = [(np.ravel(y).astype(int), np.ravel(p)) for y,p in pickle.load(open("resultados/3f_previsoes_10.pkl","rb"))]
br = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
br = br[br["BIRADS"].astype(str).str.strip() != "1"]
yb = (br["Classification"].str.lower()=="malignant").astype(int).values
pb = np.load("resultados/probs_breast_3f.npy").mean(axis=0).ravel()
assert len(yb)==len(pb)==252, (len(yb), len(pb))

def met(y,p):
    tn,fp,fn,tp = confusion_matrix(y,(p>=0.5).astype(int)).ravel()
    se=tp/(tp+fn); sp=tn/(tn+fp); pr=tp/(tp+fp)
    return dict(acc=(tp+tn)/len(y), sens=se, espec=sp, prec=pr, f1=2*pr*se/(pr+se),
                auc=roc_auc_score(y,p), lrp=se/(1-sp), lrn=(1-se)/sp, tn=tn,fp=fp,fn=fn,tp=tp)
cv = pd.DataFrame([met(y,p) for y,p in P]); ex = met(yb,pb)
print(cv.round(3).to_string()); print("media\n",cv.mean().round(3).to_string()); print("dp\n",cv.std().round(3).to_string())
print("soma CV", cv[["tn","fp","fn","tp"]].sum().to_dict()); print("externo",{k:round(float(v),3) for k,v in ex.items()})
ya=np.concatenate([y for y,_ in P]); pa=np.concatenate([p for _,p in P]); print("pooled", {k:round(float(v),3) for k,v in met(ya,pa).items()})
vl=np.array([h["val_loss"] for h in H]); print("epoca min val_loss por fold", vl.argmin(1)+1, vl.min(1).round(3), vl[:,-1].round(3))
print("acc treino final", np.mean([h["accuracy"][-1] for h in H]).round(3), "val final", np.mean([h["val_accuracy"][-1] for h in H]).round(3))

C=["#2a78d6","#e07b39","#3a9d5d","#b0489f","#8a8f98"]; AZ,LA="#1f5fae","#d1602a"
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.25})
fig,ax=plt.subplots(2,3,figsize=(16,9.5)); ep=np.arange(1,21)

a=ax[0,0]
for i,(y,p) in enumerate(P):
    f,t,_=roc_curve(y,p); a.plot(f,t,color=C[i],lw=1.3,alpha=.85,label=f"Fold {i+1} (AUC {roc_auc_score(y,p):.3f})")
a.plot([0,1],[0,1],"--",color="#aaa",lw=1); a.set(title=f"ROC — validação cruzada (BUS-BRA)\nAUC {cv.auc.mean():.3f} ± {cv.auc.std():.3f}",xlabel="1 − especificidade",ylabel="Sensibilidade"); a.legend(loc="lower right",fontsize=8.5)

a=ax[0,1]
f,t,_=roc_curve(yb,pb); a.plot(f,t,color=LA,lw=2,label=f"Teste externo — Breast-Lesions-USG (AUC {ex['auc']:.3f})")
f,t,_=roc_curve(ya,pa); a.plot(f,t,color=AZ,lw=1.5,alpha=.8,label=f"BUS-BRA, 5 folds reunidos (AUC {roc_auc_score(ya,pa):.3f})")
a.plot([0,1],[0,1],"--",color="#aaa",lw=1); a.plot(1-ex["espec"],ex["sens"],"o",color=LA,ms=7); a.annotate("limiar 0,5",(1-ex["espec"],ex["sens"]),textcoords="offset points",xytext=(8,-12),fontsize=8.5)
a.set(title="ROC — teste externo × validação cruzada",xlabel="1 − especificidade",ylabel="Sensibilidade"); a.legend(loc="lower right",fontsize=8.5)

for a,k,tt in [(ax[0,2],"loss","Curva de aprendizado — loss"),(ax[1,0],"accuracy","Curva de aprendizado — acurácia")]:
    tr=np.array([h[k] for h in H]); va=np.array([h["val_"+k] for h in H])
    for r in tr: a.plot(ep,r,color=AZ,lw=.7,alpha=.3)
    for r in va: a.plot(ep,r,color=LA,lw=.7,alpha=.3)
    a.plot(ep,tr.mean(0),color=AZ,lw=2.2,label="Treino (média dos 5 folds)"); a.plot(ep,va.mean(0),color=LA,lw=2.2,label="Validação (média dos 5 folds)")
    a.set(title=tt,xlabel="Época",ylabel=k.capitalize()); a.set_xticks(range(2,21,2)); a.legend(fontsize=8.5)

a=ax[1,1]; nm=["Sensib.","Especif.","Precisão","F1","AUC"]; ks=["sens","espec","prec","f1","auc"]; x=np.arange(5); w=.38
b1=a.bar(x-w/2,cv[ks].mean(),w,yerr=cv[ks].std(),capsize=3,color=AZ,label="BUS-BRA (validação cruzada, média ± DP)")
b2=a.bar(x+w/2,[ex[k] for k in ks],w,color=LA,label="Breast-Lesions-USG (teste externo)")
for b in list(b1)+list(b2): a.text(b.get_x()+b.get_width()/2,.03,f"{b.get_height():.2f}".replace(".",","),ha="center",color="white",fontsize=7.5,fontweight="bold")
a.set_xticks(x); a.set_xticklabels(nm); a.set_ylim(0,1.12); a.set_title("Métricas (limiar 0,5)"); a.legend(fontsize=8.5,loc="upper left"); a.grid(axis="x",visible=False)

a=ax[1,2]; x=np.arange(2)
v1=[cv.lrp.mean(),cv.lrn.mean()]; e1=[cv.lrp.std(),cv.lrn.std()]; v2=[ex["lrp"],ex["lrn"]]
b1=a.bar(x-w/2,v1,w,yerr=e1,capsize=3,color=AZ,label="BUS-BRA (validação cruzada)"); b2=a.bar(x+w/2,v2,w,color=LA,label="Breast-Lesions-USG (externo)")
for b,e in zip(list(b1)+list(b2),e1+[0,0]): a.text(b.get_x()+b.get_width()/2,(b.get_height()+e)*1.12,f"{b.get_height():.2f}".replace(".",","),ha="center",fontsize=9.5,fontweight="bold")
a.axhline(1,color="#555",lw=1,ls="--"); a.text(1.45,1.05,"1 = teste não informa",fontsize=8,ha="right",color="#555")
a.set_yscale("log"); a.set_ylim(.05,40); a.set_xticks(x); a.set_xticklabels(["LR+  (quanto maior, melhor)","LR−  (quanto menor, melhor)"]); a.set_title("Razões de verossimilhança (escala log)"); a.legend(fontsize=8.5,loc="upper right"); a.grid(axis="x",visible=False)

fig.suptitle("Modelo 3f — ResNet50 com fine-tuning na ROI recortada (224×224, 3 canais)",fontsize=14,fontweight="bold")
fig.tight_layout(rect=[0,0,1,.965]); fig.savefig("resultados/graficos/resumo_melhor_modelo_3f.png",dpi=140)
