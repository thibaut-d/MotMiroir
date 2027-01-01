import json
import re
import unittest
from html import unescape
from pathlib import Path

from entrainement.decision import ENRICHI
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
        self.assertEqual(ligne("Messages fictifs"), ["79", "16"])  # recalculés dans test_extraits
        self.assertIn("Dans les messages sans aucun problème, c'est 5 %.", METHODE)
        self.assertIn("repère 79 % des phrases à colorer et colore à tort 5 %", RAPPORT)
        decision = json.loads((RACINE / "entrainement/validation-croisee.json").read_text(encoding="utf-8"))
        plis = decision["mesures"][ENRICHI].values()
        self.assertEqual([str(round(100 * sum(p[c] for p in plis) / 25)) for c in ("rouge_rappel", "fausses_alertes")], ["79", "5"])
        livre = json.loads((RACINE / "entrainement/mesure-livre.json").read_text(encoding="utf-8"))
        c = livre["anciens_controles"]
        def part(*n):
            return str(round(100 * sum(x[0] for x in n) / sum(x[1] for x in n)))
        self.assertEqual(ligne("187 phrases"), [part(c["corpus de 2021"]["blessante"]), part(c["corpus de 2021"]["anodine"])])
        q = c["questions et longues phrases"]
        self.assertEqual(ligne("198 questions"), [part(q["blessante"]), part(q["anodine"])])
        self.assertEqual(ligne("2 340 phrases fictives"), [part(livre["reperees"]), part(livre["anodines_colorees"])])
        longues = json.loads((RACINE / "entrainement/mesure-constats.json").read_text(encoding="utf-8"))["longues, donne"]["s7"]
        self.assertEqual(ligne("482 phrases longues"), [part((longues["reperees"], longues["problemes"])), part(longues["anodines"])])
        self.assertIn(f"au moins un bon nom à {part(livre['nommees'])} % des problèmes", METHODE)
        self.assertIn(f"retenus dans l'annotation ({part(livre['affiches'])} %)", METHODE)
        sans = livre["sans_destinataire"]
        self.assertIn(f"repère {part(sans['reperees'])} % des problèmes sur les 2 340 phrases variées et colore à tort {part(sans['anodines_colorees'])} %", METHODE)
        for texte in ("1,6 Mo", "0,5 ms", "de 0,26 à 0,35", "540 messages", "696", "21 464", "9 844", "48 "):
            self.assertIn(texte, METHODE)
            self.assertIn(texte.replace("de 0,26 à 0,35", "0,26"), RAPPORT)
        self.assertIn("| Fausses alertes | 13,3 % | **7,9 %** |", RAPPORT)
        self.assertIn("| Rappel rouge | 0,799 | 0,732 |", RAPPORT)
        self.assertEqual(re.findall(r'data-nombre="(\d+)"', INDEX), ligne("Messages fictifs"))
        self.assertEqual(re.findall(r"<figcaption>(\d+) ", INDEX), ligne("Messages fictifs"))

    def test_chiffres_de_l_experience(self):
        texte = re.sub(r"<[^>]+>", "", (RACINE / "app/experience.html").read_text(encoding="utf-8").replace("\u00a0", " "))
        r = json.loads((RACINE / "donnees/v1/complement/parle/resultat-controle.json").read_text(encoding="utf-8"))
        livre = json.loads((RACINE / "entrainement/mesure-livre.json").read_text(encoding="utf-8"))
        avant, n = r["reference"]["reunis"], livre["anciens_controles"]["français parlé"]
        types = [t for t in n if t not in ("anodine", "affiches", "accuse")]
        colores, _, total = (sum(n[t][i] for t in types) for i in range(3))
        self.assertIn("Sur 1 096 phrases à problème jamais apprises, il en colore {} mais ne donne un bon nom que pour {}.".format(livre["reperees"][0], livre["nommees"][0]), texte)
        self.assertIn(f"{avant['A2'][1]} insultes sur {avant['A2'][2]} il y a peu, {n['A2'][1]} sur {n['A2'][2]} depuis", texte)
        self.assertIn("Sur 1 244 phrases anodines aux sujets très variés, il en colore {}, soit une sur huit.".format(livre["anodines_colorees"][0]), texte)
        self.assertEqual(ligne(f"{total + n['anodine'][2]} phrases"), [str(round(100 * colores / total)), str(round(100 * n["anodine"][0] / n["anodine"][2]))])
        self.assertEqual([livre["reperees"][1], livre["anodines_colorees"][1]], [1096, 1244])
        self.assertAlmostEqual(livre["affiches"][0] / livre["affiches"][1], 0.46, delta=0.005)
        self.assertIn("seuls 46 sur 100 sont retenus", texte)
        self.assertIn("Il colore à tort 16 phrases sans problème sur 100, et 5 sur 100 quand tout le message est sans problème.", texte)
        modele = charger_modele(RACINE / "app/modele-donnees.js")
        self.assertNotEqual(analyser(modele, "Tu es un sorcier du clavier.", "proche")["teinte"], "aucune")
        for registre in ("proche", "non_precise"):
            self.assertEqual(analyser(modele, "Je préfère quand tu te tais.", registre)["teinte"], "aucune")
        sans = livre["sans_destinataire"]
        self.assertIn("il repère {} des 1 096 phrases à problème, mais colore à tort {} des 1 244 phrases anodines, soit 16 sur 100".format(sans["reperees"][0], sans["anodines_colorees"][0]), texte)
        c = json.loads((RACINE / "entrainement/mesure-compliments-2.json").read_text(encoding="utf-8"))["controle"]
        constats = json.loads((RACINE / "entrainement/mesure-constats.json").read_text(encoding="utf-8"))["controle, donne"]["s7"]["anodines"]
        self.assertIn("Sur {1} compliments jamais appris, il en colore encore {0}, contre {2} avant".format(*constats, c["en ligne"]["compliments_colores"][0]), texte)

    def test_chiffres_des_deux_modeles(self):
        q = json.loads((RACINE / "entrainement/banc.json").read_text(encoding="utf-8"))["qualite"]
        petit, deux = q["rapide"], q["deux-vitesses"]
        ref, longues = "reference, non_precise", "longues, non_precise"
        experience, accueil = (re.sub(r"<[^>]+>", "", x) for x in ((RACINE / "app/experience.html").read_text(encoding="utf-8").replace("\u00a0", " "), INDEX))
        i, d = ([m["contrôle 11"][k]["colorees"] for m in (deux, petit)] for k in ("innocent", "desagreable"))
        total = deux["contrôle 11"]["innocent"]["total"]
        self.assertEqual(total, deux["contrôle 11"]["desagreable"]["total"])
        self.assertIn(f"{i[0]} messages sans problème colorés à tort sur {total}, au lieu de {i[1]}, et {d[0]} messages désagréables repérés sur {total}, au lieu de {d[1]}.", accueil)
        self.assertIn(f"Sur {total} messages courts sans problème, jamais vus, les deux modèles ensemble en colorent {i[0]}, contre {i[1]} pour le petit seul.", experience)
        self.assertIn(f"Sur les 1 244 phrases anodines, {deux[ref]['anodines'][0]} au lieu de {petit[ref]['anodines'][0]}.", experience)
        milliers = lambda n: f"{n:,}".replace(",", " ")
        self.assertIn(f"ils en repèrent {milliers(deux[ref]['reperees'])} et donnent un bon nom à {deux[ref]['nommees']}, contre {petit[ref]['reperees']} et {petit[ref]['nommees']} pour le petit seul.", experience)
        part = lambda n, t: str(round(100 * n / t))
        for debut, valeurs in (
            (f"{2 * total} messages courts jamais vus", [part(i[1], total), part(i[0], total)]),
            ("Les mêmes : désagréables", [part(d[1], total), part(d[0], total)]),
            ("Phrases variées : sans problème", [part(*m[ref]["anodines"]) for m in (petit, deux)]),
            ("Phrases variées : problèmes repérés", [part(m[ref]["reperees"], m[ref]["problemes"]) for m in (petit, deux)]),
            ("Phrases variées : problèmes bien nommés", [part(m[ref]["nommees"], m[ref]["problemes"]) for m in (petit, deux)]),
            ("Phrases longues : problèmes repérés", [part(m[longues]["reperees"], m[longues]["problemes"]) for m in (petit, deux)]),
        ):
            self.assertEqual(ligne(debut), valeurs, debut)

    def test_chiffres_du_post(self):
        post = (RACINE / "docs/post-linkedin.md").read_text(encoding="utf-8").split("---\n", 1)[1]
        banc = json.loads((RACINE / "entrainement/banc.json").read_text(encoding="utf-8"))
        c = banc["qualite"]["deux-vitesses"]["contrôle 11"]
        d, i = c["desagreable"], c["innocent"]
        self.assertIn(f"Sur {d['total'] + i['total']} phrases difficiles", post)
        self.assertIn(f"ils repèrent ensemble {round(100 * d['colorees'] / d['total'])} % des messages désagréables, "
                      f"mais colorent à tort {round(100 * i['colorees'] / i['total'])} % des messages innocents", post)
        vitesse = banc["vitesse"]["modes"]
        self.assertIn(f"Un premier modèle de {vitesse['rapide']['mo']} Mo".replace(".", ","), post)
        self.assertAlmostEqual(vitesse["deux-vitesses"]["mo"] - vitesse["rapide"]["mo"], 64, delta=1)
        self.assertIn("Un second, d'environ 64 Mo", post)
        self.assertIn("« Tu es un sorcier du clavier » les inquiète", post)
        modele = charger_modele(RACINE / "app/modele-donnees.js")
        for registre in ("proche", "non_precise"):
            self.assertNotEqual(analyser(modele, "Tu es un sorcier du clavier", registre)["teinte"], "aucune")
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
        self.assertIn('href="preferences.html"', INDEX)

    def test_ancien_nom_absent(self):
        # Les noms internes (window.MotMiroir…, MOTMIROIR_…) restent, dans les scripts seulement.
        for page in (RACINE / "app").glob("*.html"):
            self.assertNotIn("motmiroir", re.sub(r"<script[^>]*>.*?</script>", "", page.read_text(encoding="utf-8"), flags=re.S).lower(), page.name)

    def test_marque_et_icone(self):
        self.assertTrue((RACINE / "app" / "icone.svg").is_file())
        for page in ("index.html", "contribuer.html", "proposer.html", "experience.html", "regles.html", "cours.html", "preferences.html", "methode.html", "contact.html"):
            html = (RACINE / "app" / page).read_text(encoding="utf-8")
            self.assertIn('<link rel="icon" href="icone.svg"', html, page)
            marque = re.search(r'class="marque">(.*?)</(?:a|strong)>', html)
            if page not in ("methode.html", "contact.html"):  # ces deux pages n'ont pas de barre
                self.assertEqual(re.sub(r"<[^>]+>", "", marque[1]), "Le pèse-mots", page)

    def test_memes_onglets_partout(self):
        for page in ("index.html", "contribuer.html", "proposer.html", "experience.html", "regles.html", "cours.html", "preferences.html"):
            html = (RACINE / "app" / page).read_text(encoding="utf-8")
            nav = re.search(r'<nav class="onglets".*?</nav>', html)[0]
            self.assertEqual(re.findall(r">([^<]+)</a>", nav), ["Relire", "Comprendre", "Contribuer", "L'expérience"], page)

    def test_electricite_de_l_accueil(self):
        experience = (RACINE / "app" / "experience.html").read_text(encoding="utf-8").replace("\u00a0", " ")
        petit, langue, llm = (float(x.replace(",", ".")) for x in re.findall(r"<strong>([\d,]+) Wh</strong>", experience))
        message = petit + langue  # quatre phrases
        self.assertIn(f"Environ {message:.3f} Wh par message".replace(".", ","), INDEX)
        self.assertIn(f"Environ {llm:.2f} Wh par demande".replace(".", ","), INDEX)
        self.assertIn(f"environ {round(llm / message, -1):.0f} fois moins", INDEX)
        self.assertIn(f"et {round(llm / langue, -1):.0f} fois plus grand que le deuxième", experience)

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
