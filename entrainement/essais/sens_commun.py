"""Exploration du sens des mots, étape 1 : données de s7, jeux déjà ouverts et notes de s7, écrits dans DOSSIER.

Usage, depuis la racine : PYTHONPATH=. python entrainement/essais/sens_commun.py DOSSIER donnees, puis … DOSSIER commun
"""
import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="2"
import json,sys,time,pickle
import numpy as np
from pathlib import Path
from scipy.sparse import csr_matrix,hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
S=Path(sys.argv[1]); quoi=sys.argv[2]
from entrainement.entrainer import _matrice,cibles
from entrainement.inference import charger_modele,probabilites
from entrainement.pretraitement import mots
from entrainement import mesure_vocabulaire as mvo, indices as ind, mesure_reference as mr
from entrainement.controle_courts import lignes,gardees,V1
from entrainement.donnees import FAMILLES_ROUGES
cache=S/"donnees.pkl"
if quoi=="donnees":
    o,d,_=mvo.preparer("s7",None); a,_=ind.sans_destinataire(d); pickle.dump((d,a),open(cache,"wb"))
    print(len(d),len(a)); sys.exit()
def jeux():
    r={}
    ref=mr.lire(); print(len(ref),sorted(ref[0]))
    r["reference"]=[(e["texte"],int(any(c[0] in FAMILLES_ROUGES for c in e["criteres"]))) for e in ref]
    for n in (4,5,6,7,8):
        r[f"controle{n}"]=[(e["texte"],int(e["attendu"]=="désagréable" or e["attendu"]=="desagreable")) for e in gardees(lignes(V1/f"controle-saisies{n}/controle.jsonl"))]
    r["images 7+8"]=[(e["texte"],int(e["famille"]=="image négative")) for n in(7,8) for e in gardees(lignes(V1/f"controle-saisies{n}/controle.jsonl")) if e["famille"].startswith("image")]
    return r
d,a=pickle.load(open(cache,"rb"))
J=jeux(); print({k:(len(v),sum(y for _,y in v)) for k,v in J.items()})
m=charger_modele("app/modele-donnees.js"); index=m["traits"]
connu=[e for e in a if "connus" not in e or "rouge" in e["connus"]]
y=np.array([int("rouge" in cibles(e)) for e in connu]); w=np.array([e.get("poids",1.0) for e in connu]); print("apprises",len(connu),y.mean())
tr=ind.choisir("mspw")
X=_matrice(connu,index,tr)
def F(l): return _matrice([{"texte":t,"registre":"non_precise"} for t,_ in l],index,tr)
XJ={k:F(v) for k,v in J.items()}
probas={k:np.array([probabilites(m,t,"non_precise",tr)["rouge"] for t,_ in v]) for k,v in J.items()}

np.savez(S/"commun.npz",y=y,w=w,textes=np.array([e["texte"] for e in connu],dtype=object),**{"p_"+k:probas[k] for k in J})
pickle.dump(J,open(S/"jeux.pkl","wb"))
