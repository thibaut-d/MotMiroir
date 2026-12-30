"""Exploration du sens des mots, étape 2 : petit réseau sur la moyenne des vecteurs.

Usage : PYTHONPATH=. python entrainement/essais/sens_reseau.py DOSSIER DIMENSIONS MOTS_MAX PASSAGES GRAINE   (MOTS_MAX 0 : tout le dictionnaire)
"""
import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="2"
import sys,pickle,time,warnings; warnings.filterwarnings("ignore")
import numpy as np
from pathlib import Path
from sklearn.neural_network import MLPClassifier
from entrainement.vecteurs_complets import charger,a_l_echelle
S=Path(sys.argv[1]); dim,mots_max,epoques,graine=map(int,sys.argv[2:6]); t0=time.time()
c=np.load(S/"commun.npz",allow_pickle=True); J=pickle.load(open(S/"jeux.pkl","rb"))
textes=list(c["textes"]); y,w=c["y"],c["w"]
idx,T=charger(dim)
if mots_max: idx={f:i for f,i in idx.items() if i<mots_max}
mo=a_l_echelle(idx,T,textes[:3000])
def dense(ts):
    u=sorted(set(ts)); D=np.array([mo(t) for t in u],dtype=np.float32); r={t:i for i,t in enumerate(u)}; return D[[r[t] for t in ts]]
D=dense(textes)
h=MLPClassifier((128,),alpha=1e-3,max_iter=epoques,batch_size=256,random_state=graine).fit(D,y,sample_weight=w/w.mean())
np.savez(S/f"r-{dim}-{mots_max}-{epoques}-{graine}.npz",**{k:h.predict_proba(dense([t for t,_ in v]))[:,1] for k,v in J.items()})
print(sys.argv[2:],round(time.time()-t0),"s",flush=True)
