"""Copie d'essai du site avec un autre modèle de langue, à poser à une adresse non annoncée. app/ n'est pas modifié.

Usage : python -m outils.preparer_essai_modele LIVRABLE   (LIVRABLE : langue.onnx, jetons.json, tetes.json et reglage.json, écrit par entrainement/controle_grand.py)
Écrit dist-modele/, avec un encadré qui donne le temps de chargement et le temps par phrase, et rien d'autre : ces mesures restent dans la page.
"""
import json
import shutil
import sys
from pathlib import Path

from outils.preparer_site import RACINE, preparer

ENCADRE = """// Page d'essai : temps de chargement et de réponse du modèle de langue, affichés en bas de l'écran. Rien n'est envoyé.
(function (global) {
  "use strict";
  const debut = performance.now(), durees = [], envois = new Map(), Origine = global.Worker;
  let texte = "Essai du nouveau modèle : chargement…", cadre;
  const montrer = (t) => { texte = t; if (cadre) cadre.textContent = t; };
  global.Worker = class extends Origine {
    constructor(...a) {
      super(...a);
      let pret = "";
      this.addEventListener("message", ({ data }) => {
        const t = performance.now();
        if (data.echec) return montrer("Essai : échec du chargement (" + data.echec + ")");
        if (data.pret) pret = "Essai : prêt en " + ((t - debut) / 1000).toFixed(1) + " s";
        else if (envois.has(data.entree)) {
          durees.push(t - envois.get(data.entree));
          envois.delete(data.entree);
        }
        const tri = [...durees].sort((x, y) => x - y);
        montrer(pret + (tri.length ? " · " + Math.round(tri[tri.length >> 1]) + " ms par phrase (médiane de " + tri.length + ")" : ""));
      });
      this.addEventListener("error", (e) => montrer("Essai : échec (" + (e.message || "chargement impossible") + ")"));
    }
    postMessage(entree) { envois.set(entree, performance.now()); super.postMessage(entree); }
  };
  document.addEventListener("DOMContentLoaded", () => {
    cadre = document.createElement("p");
    cadre.id = "essai";
    cadre.textContent = texte;
    document.body.append(cadre);
  });
})(window);
"""
STYLE = "\n#essai { position: fixed; bottom: 0; left: 0; right: 0; margin: 0; padding: .4rem .8rem; background: #222; color: #fff; font-size: .85rem; text-align: center; z-index: 9; }\n"


def essai(livrable, sortie=RACINE / "dist-modele"):
    d, langue = Path(livrable), sortie / "langue"
    r = json.loads((d / "reglage.json").read_text(encoding="utf-8"))["reglage"]
    preparer(dist=sortie)
    for nom in ("langue.onnx", "jetons.json", "tetes.json"):
        shutil.copy(d / nom, langue / nom)
    seuils = {"seuil": r["couleur"], "seuil_non_precise": r["couleur_non_precise"], "raisons": r["raisons"]}
    # « seule » n'a pas été réglée pour ce modèle : l'essai porte sur les deux vitesses.
    (langue / "reglage.js").write_text(f"window.MOTMIROIR_LANGUE = {json.dumps({'melange': {'part': 0.5, **seuils}, 'seule': {'seule': True, **seuils}})};\n", encoding="utf-8", newline="\n")
    (sortie / "essai.js").write_text(ENCADRE, encoding="utf-8", newline="\n")
    modes = sortie / "modes.js"
    t = modes.read_text(encoding="utf-8")
    assert '"pese-mots.mode"' in t
    modes.write_text(t.replace('"pese-mots.mode"', '"pese-mots.mode-essai"'), encoding="utf-8", newline="\n")  # sans toucher au choix fait sur le vrai site
    for page in sortie.glob("*.html"):
        t = page.read_text(encoding="utf-8").replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
        if page.name == "index.html":
            assert t.count('<script src="langue/client.js" defer></script>') == 1
            t = t.replace('<script src="langue/client.js" defer></script>', '<script src="essai.js" defer></script>\n<script src="langue/client.js" defer></script>')
        page.write_text(t, encoding="utf-8", newline="\n")
    css = next(sortie.glob("*.css"))
    css.write_text(css.read_text(encoding="utf-8") + STYLE, encoding="utf-8", newline="\n")
    import gzip
    for f in sortie.rglob("*.gz"):
        f.write_bytes(gzip.compress(f.with_suffix("").read_bytes(), 9, mtime=0))
    e = sortie / "essai.js"
    (sortie / "essai.js.gz").write_bytes(gzip.compress(e.read_bytes(), 9, mtime=0))
    return sortie


if __name__ == "__main__":
    print(essai(sys.argv[1]), sum(f.stat().st_size for f in (RACINE / "dist-modele/langue").glob("*.gz")) / 1e6, "Mo compressés")
