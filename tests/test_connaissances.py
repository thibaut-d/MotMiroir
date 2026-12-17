import tempfile
import unittest
from pathlib import Path

from outils.verifier_connaissances import SECTIONS, citations, lire_sources, verifier

RACINE = Path(__file__).resolve().parents[1]

ENTETE = ("> Fiche du corpus de connaissances MotMiroir · rédigée le 2026-12-17"
          " · niveau de preuve : {niveau}")

SOURCE = """# Sources du corpus de connaissances

### {id}
Auteur, A. (2015). *Titre*. Éditeur.
- Accès : ouvrage · consulté le 2026-12-17
- Statut : {statut}
- Cité dans : {cite_dans}
"""


def fiche(niveau="B", sections=SECTIONS, corps="Selon l’auteur [AUTEUR-2015, p. 3].",
          a_verifier=1):
    lignes = ["# Approche", "", ENTETE.format(niveau=niveau), ""]
    for titre in sections:
        lignes += [f"## {titre}", ""]
        if titre.startswith("À vérifier"):
            lignes += [f"- point {i}" for i in range(a_verifier)]
        else:
            lignes.append(corps)
        lignes.append("")
    return "\n".join(lignes)


class TestCitations(unittest.TestCase):
    def test_citation_avec_page(self):
        self.assertEqual(citations("voir [ROSENBERG-2015, p. 41]"), {"ROSENBERG-2015"})

    def test_plusieurs_identifiants(self):
        self.assertEqual(citations("[GOTTMAN-1999 ; KUBANY-1992a]"),
                         {"GOTTMAN-1999", "KUBANY-1992a"})

    def test_source_sans_date(self):
        self.assertEqual(citations("[CNVC-SD]"), {"CNVC-SD"})

    def test_lien_et_case_ignores(self):
        self.assertEqual(citations("[ABC-2020](https://x) - [ ] tâche [x]"), set())


class TestVerifier(unittest.TestCase):
    def corpus(self, fiche_texte=None, statut="lu en entier", cite_dans="approche",
               source_id="AUTEUR-2015", extra=""):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = Path(self.tmp.name)
        (d / "approches").mkdir()
        (d / "approches" / "approche.md").write_text(
            fiche_texte if fiche_texte is not None else fiche(), encoding="utf-8")
        (d / "sources.md").write_text(
            SOURCE.format(id=source_id, statut=statut, cite_dans=cite_dans) + extra,
            encoding="utf-8")
        return d

    def test_corpus_valide(self):
        self.assertEqual(verifier(self.corpus()), [])

    def test_lire_sources(self):
        s = lire_sources(self.corpus() / "sources.md")
        self.assertEqual(s, {"AUTEUR-2015": {"statut": "lu en entier",
                                             "cite_dans": {"approche"}}})

    def test_bloc_de_code_ignore_dans_sources(self):
        exemple = "\n```text\n### NOM-ANNÉE\n- Statut : lu en entier\n```\n"
        s = lire_sources(self.corpus(extra=exemple) / "sources.md")
        self.assertEqual(set(s), {"AUTEUR-2015"})

    def test_apostrophe_droite_acceptee(self):
        sections = [s.replace("’", "'") for s in SECTIONS]
        self.assertEqual(verifier(self.corpus(fiche(sections=sections))), [])

    def test_section_manquante(self):
        sections = [s for s in SECTIONS if s != "Gradation"]
        erreurs = verifier(self.corpus(fiche(sections=sections)))
        self.assertTrue(any("Gradation" in e for e in erreurs), erreurs)

    def test_niveau_invalide(self):
        erreurs = verifier(self.corpus(fiche(niveau="E")))
        self.assertTrue(any("niveau de preuve" in e for e in erreurs), erreurs)

    def test_citation_inconnue(self):
        erreurs = verifier(self.corpus(fiche(corps="Voir [AUTEUR-2015] et [ABSENT-2001].")))
        self.assertTrue(any("ABSENT-2001" in e for e in erreurs), erreurs)

    def test_source_jamais_citee(self):
        extra = SOURCE.split("\n", 2)[2].format(id="SEULE-2000", statut="lu en entier",
                                               cite_dans="approche")
        erreurs = verifier(self.corpus(extra=extra))
        self.assertTrue(any("jamais citée" in e for e in erreurs), erreurs)

    def test_cite_dans_incoherent(self):
        erreurs = verifier(self.corpus(cite_dans="autre"))
        self.assertTrue(any("Cité dans" in e for e in erreurs), erreurs)

    def test_statut_invalide(self):
        erreurs = verifier(self.corpus(statut="lu rapidement"))
        self.assertTrue(any("Statut" in e for e in erreurs), erreurs)

    def test_citation_trop_longue(self):
        longue = "« " + " ".join(["mot"] * 16) + " » [AUTEUR-2015]"
        erreurs = verifier(self.corpus(fiche(corps=longue)))
        self.assertTrue(any("15 mots" in e for e in erreurs), erreurs)

    def test_trop_de_points_a_verifier(self):
        erreurs = verifier(self.corpus(fiche(a_verifier=6)))
        self.assertTrue(any("À vérifier" in e for e in erreurs), erreurs)

    def test_citation_dans_synthese(self):
        d = self.corpus(cite_dans="approche, synthese")
        (d / "synthese.md").write_text("Voir [AUTEUR-2015].", encoding="utf-8")
        self.assertEqual(verifier(d), [])

    def test_vrai_corpus(self):
        self.assertEqual(verifier(RACINE / "docs" / "connaissances"), [])
