import json
import re
import unittest
from html import unescape
from pathlib import Path

from entrainement.inference import analyser, charger_modele

RACINE = Path(__file__).resolve().parent.parent
INDEX = (RACINE / "app" / "index.html").read_text(encoding="utf-8").replace("\u00a0", " ")
METHODE = (RACINE / "app" / "methode.html").read_text(encoding="utf-8").replace("\u00a0", " ")
REGLES = (RACINE / "app" / "regles.html").read_text(encoding="utf-8")
CONTRIBUER = (RACINE / "app" / "contribuer.html").read_text(encoding="utf-8")
CONTACT = (RACINE / "app" / "contact.html").read_text(encoding="utf-8").replace("\u00a0", " ")
RAPPORT = (RACINE / "entrainement" / "README.md").read_text(encoding="utf-8")
ADRESSE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def ligne(debut):
    m = re.search(rf"<tr><td>{debut}.*?</tr>", METHODE)
    return re.findall(r"(\d+) %", m.group(0))


class Textes(unittest.TestCase):
    def test_chiffres_du_rapport(self):
        self.assertEqual(ligne("Messages fictifs"), ["78", "15"])  # recalculés dans test_extraits
        self.assertIn("Dans les messages sans aucun problème, c'est 4 %.", METHODE)
        self.assertIn("repère 78 % des phrases à colorer et colore à tort 4 %", RAPPORT)
        decision = json.loads((RACINE / "entrainement/validation-croisee.json").read_text(encoding="utf-8"))
        plis = decision["mesures"]["N+llm+ajout-n"].values()
        self.assertEqual([str(round(100 * sum(p[c] for p in plis) / 25)) for c in ("rouge_rappel", "fausses_alertes")], ["78", "4"])
        c = json.loads((RACINE / "donnees/v1/complement/resultat-controle-nommer.json").read_text(encoding="utf-8"))["variante"]
        def part(*n):
            return str(round(100 * sum(x[0] for x in n) / sum(x[1] for x in n)))
        self.assertEqual(ligne("187 phrases"), [part(c["historique"]["blessante"]), part(c["historique"]["anodine"])])
        q, l = c["fictif"]["question"], c["fictif"]["longue"]
        self.assertEqual(ligne("198 questions"), [part(q["blessante"], l["blessante"]), part(q["anodine"], l["anodine"])])
        for texte in ("838 Ko", "0,5 ms", "de 0,26 à 0,35", "540 messages", "696", "6 108", "9 844", "48 "):
            self.assertIn(texte, METHODE)
            self.assertIn(texte.replace("de 0,26 à 0,35", "0,26"), RAPPORT)
        self.assertIn("| Fausses alertes | 13,3 % | **7,9 %** |", RAPPORT)
        self.assertIn("| Rappel rouge | 0,799 | 0,732 |", RAPPORT)
        self.assertEqual(re.findall(r'data-nombre="(\d+)"', INDEX), ligne("Messages fictifs"))
        self.assertEqual(re.findall(r"<figcaption>(\d+) ", INDEX), ligne("Messages fictifs"))

    def test_chiffres_de_l_experience(self):
        texte = re.sub(r"<[^>]+>", "", (RACINE / "app/experience.html").read_text(encoding="utf-8").replace("\u00a0", " "))
        r = json.loads((RACINE / "donnees/v1/complement/parle/resultat-controle.json").read_text(encoding="utf-8"))
        avant, n = r["reference"]["reunis"], r["modele-n"]["types"]["reunis"]
        self.assertTrue(r["modele-n"]["accepte"])
        types = [t for t in n if t not in ("anodine", "affiches", "accuse")]
        colores, nommes, total = (sum(n[t][i] for t in types) for i in range(3))
        self.assertIn(f"Sur {total} phrases blessantes mises de côté, il en colore {colores} mais ne donne le bon nom que pour {nommes}.", texte)
        self.assertIn(f"{avant['A2'][1]} insultes sur {avant['A2'][2]} il y a peu, {n['A2'][1]} sur {n['A2'][2]} depuis", texte)
        self.assertIn(f"Sur {n['anodine'][2]} phrases anodines écrites pour le tromper, il en colore {n['anodine'][0]}.", texte)
        self.assertEqual(ligne(f"{total + n['anodine'][2]} phrases"), [str(round(100 * colores / total)), str(round(100 * n["anodine"][0] / n["anodine"][2]))])
        self.assertEqual(round(10 * n["affiches"][0] / n["affiches"][1]), 7)
        plis = json.loads((RACINE / "entrainement/validation-croisee.json").read_text(encoding="utf-8"))["mesures"]["N+llm+ajout-n"].values()
        longues = [sum(p["reperage"]["21+ mots"][i] for p in plis) for i in (0, 1)]
        self.assertIn(f"que {round(100 * longues[0] / longues[1])} problèmes sur 100", texte)
        self.assertIn("Il colore à tort 15 phrases sans problème sur 100, et 4 sur 100 quand tout le message est sans problème.", texte)
        modele = charger_modele(RACINE / "app/modele-donnees.js")
        self.assertIn("A2", analyser(modele, "Tu es un ange.", "proche")["criteres"])
        self.assertEqual(analyser(modele, "Connard.", "proche")["teinte"], "aucune")

    def test_chiffres_du_post(self):
        post = (RACINE / "docs/post-linkedin.md").read_text(encoding="utf-8").split("---\n", 1)[1]
        repere, a_tort = ligne("Messages fictifs")
        self.assertIn(f"il repère quand même {repere} % des phrases à problème et colore à tort {a_tort} % des phrases sans problème", post)
        self.assertIn(f"Sur des phrases écrites pour le piéger, c'est {ligne('356 phrases')[1]} %.", post)
        self.assertIn("Un modèle de 838 Ko", post)
        self.assertIn("« Tu es un ange » l'inquiète", post)
        modele = charger_modele(RACINE / "app/modele-donnees.js")
        for registre in ("proche", "non_precise"):
            self.assertNotEqual(analyser(modele, "Tu es un ange", registre)["teinte"], "aucune")
        self.assertNotIn("motmiroir", post.lower())

    def test_fournisseur_nomme_pres_du_bouton(self):
        apres = INDEX[INDEX.index('id="demander"'):][:400]
        self.assertIn("OpenAI", apres)
        self.assertNotIn("Anthropic", INDEX + METHODE)  # à remettre si Claude est ajouté au service

    def test_autre_llm_toujours_propose(self):
        copier = INDEX[INDEX.index('<details id="copier"'):]
        self.assertNotIn("hidden", copier[:copier.index("</summary>")])
        self.assertIn("LLM plus puissant", INDEX)

    def test_aucune_adresse(self):
        for dossier in ("app", "serveur", "deploy", "outils"):
            for f in (RACINE / dossier).rglob("*"):
                if f.is_file() and f.suffix in {".html", ".js", ".css", ".py", ".md", ".json", ".yml", ".caddy", ".example"}:
                    adresses = {a for a in ADRESSE.findall(f.read_text(encoding="utf-8")) if not a.endswith("example.test") and a != "git@github.com"}
                    self.assertEqual(adresses, set(), f.name)

    def test_source_des_prenoms(self):
        self.assertIn("Fichier des prénoms de l'INSEE", METHODE)
        self.assertIn("Licence Ouverte", METHODE)

    def test_liens(self):
        self.assertIn("https://www.linkedin.com/in/", INDEX)
        self.assertNotIn("github.com", INDEX)
        self.assertIn('href="contact.html"', INDEX)
        self.assertIn('href="methode.html"', INDEX)

    def test_ancien_nom_absent(self):
        # Les noms internes (window.MotMiroir…, MOTMIROIR_…) restent, dans les scripts seulement.
        for page in (RACINE / "app").glob("*.html"):
            self.assertNotIn("motmiroir", re.sub(r"<script[^>]*>.*?</script>", "", page.read_text(encoding="utf-8"), flags=re.S).lower(), page.name)

    def test_marque_et_icone(self):
        self.assertTrue((RACINE / "app" / "icone.svg").is_file())
        for page in ("index.html", "contribuer.html", "proposer.html", "experience.html", "regles.html", "cours.html", "methode.html", "contact.html"):
            html = (RACINE / "app" / page).read_text(encoding="utf-8")
            self.assertIn('<link rel="icon" href="icone.svg"', html, page)
            marque = re.search(r'class="marque">(.*?)</(?:a|strong)>', html)
            if page not in ("methode.html", "contact.html"):  # ces deux pages n'ont pas de barre
                self.assertEqual(re.sub(r"<[^>]+>", "", marque[1]), "Le pèse-mots", page)

    def test_memes_onglets_partout(self):
        for page in ("index.html", "contribuer.html", "proposer.html", "experience.html", "regles.html", "cours.html"):
            html = (RACINE / "app" / page).read_text(encoding="utf-8")
            nav = re.search(r'<nav class="onglets".*?</nav>', html)[0]
            self.assertEqual(re.findall(r">([^<]+)</a>", nav), ["Relire", "Comprendre", "Contribuer", "L'expérience"], page)

    def test_licence_et_effacement_annonces(self):
        avant = CONTRIBUER[:CONTRIBUER.index('id="envoyer"')]
        self.assertIn("CC BY 4.0", avant)
        self.assertIn("relu avant d'être publié", avant)
        self.assertIn("effacés au bout d'un an", METHODE)

    def test_aucun_script_ni_style_en_ligne(self):
        for page in (INDEX, METHODE, CONTACT, REGLES, CONTRIBUER):
            self.assertIsNone(re.search(r"<script(?![^>]*src=)|<style|\sstyle=|\son\w+=", page))

    def test_formulaire(self):
        self.assertEqual(re.findall(r'name="(\w+)"', CONTACT.split("<form")[1]), ["sujet", "message", "email", "site"])
        self.assertIn('method="post" action="/contact/envoyer"', CONTACT)
        self.assertNotIn("<script", CONTACT)

    def test_fichiers_references_existent(self):
        for page in (INDEX, METHODE, CONTACT, REGLES, CONTRIBUER):
            for f in re.findall(r'(?:src|href)="([\w.-]+\.(?:js|css|html))"', page):
                self.assertTrue((RACINE / "app" / f).exists(), f)
        self.assertNotIn("&amp;amp;", unescape(INDEX))


if __name__ == "__main__":
    unittest.main()
