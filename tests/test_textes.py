import re
import unittest
from html import unescape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
INDEX = (RACINE / "app" / "index.html").read_text(encoding="utf-8").replace("\u00a0", " ")
METHODE = (RACINE / "app" / "methode.html").read_text(encoding="utf-8").replace("\u00a0", " ")
CONTACT = (RACINE / "app" / "contact.html").read_text(encoding="utf-8").replace("\u00a0", " ")
RAPPORT = (RACINE / "entrainement" / "README.md").read_text(encoding="utf-8")
COURTES = (RACINE / "docs/superpowers/specs/2026-12-22-phrases-courtes-design.md").read_text(encoding="utf-8")
ADRESSE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def ligne(debut):
    m = re.search(rf"<tr><td>{debut}.*?</tr>", METHODE)
    return re.findall(r"(\d+) %", m.group(0))


class Textes(unittest.TestCase):
    def test_chiffres_du_rapport(self):
        self.assertEqual(ligne("Messages fictifs"), ["73", "8"])
        self.assertIn("repère 73 % des phrases à colorer et colore à tort 8 %", RAPPORT)
        self.assertEqual(ligne("60 messages"), ["86", "20"])
        self.assertIn("0,63 / 0,86", RAPPORT)
        self.assertIn("**20 %** (13 sur 64)", RAPPORT)
        self.assertEqual(ligne("117 phrases"), ["72", "23"])
        self.assertIn("43 sur 60 (72 %)", COURTES)
        self.assertIn("13 sur 57 (23 %)", COURTES)
        for texte in ("851 Ko", "0,15 ms", "de 0,26 à 0,35", "540 messages", "696", "48 "):
            self.assertIn(texte, METHODE)
            self.assertIn(texte, RAPPORT)
        self.assertIn("contre 80 % et 13 % sans cette règle", RAPPORT)
        self.assertEqual(re.findall(r'data-nombre="(\d+)"', INDEX), ligne("Messages fictifs"))
        self.assertEqual(re.findall(r"<figcaption>(\d+) ", INDEX), ligne("Messages fictifs"))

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

    def test_aucun_script_ni_style_en_ligne(self):
        for page in (INDEX, METHODE, CONTACT):
            self.assertIsNone(re.search(r"<script(?![^>]*src=)|<style|\sstyle=|\son\w+=", page))

    def test_formulaire(self):
        self.assertEqual(re.findall(r'name="(\w+)"', CONTACT.split("<form")[1]), ["sujet", "message", "email", "site"])
        self.assertIn('method="post" action="/contact/envoyer"', CONTACT)
        self.assertNotIn("<script", CONTACT)

    def test_fichiers_references_existent(self):
        for page in (INDEX, METHODE, CONTACT):
            for f in re.findall(r'(?:src|href)="([\w.-]+\.(?:js|css|html))"', page):
                self.assertTrue((RACINE / "app" / f).exists(), f)
        self.assertNotIn("&amp;amp;", unescape(INDEX))


if __name__ == "__main__":
    unittest.main()
