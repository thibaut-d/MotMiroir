import json
import shutil
import subprocess
import unittest
from pathlib import Path

from entrainement.controle_sens import milieu
from entrainement.inference import _colore, analyser, charger_modele, probabilites


class Melange(unittest.TestCase):
    def test_seule_la_couleur_change(self):
        s7 = charger_modele("app/modele-donnees.js")
        avant = probabilites(s7, "Tu es nul.", "non_precise")
        apres = probabilites({**s7, "langue": lambda t, r: {"rouge": -20.0}, "part_du_sac": 0.5}, "Tu es nul.", "non_precise")
        self.assertLess(apres["rouge"], 0.01)
        self.assertEqual({n: p for n, p in avant.items() if n != "rouge"}, {n: p for n, p in apres.items() if n != "rouge"})

    def test_les_raisons_aussi_quand_on_le_demande(self):
        s7 = charger_modele("app/modele-donnees.js")
        notes = lambda t, r: dict.fromkeys(s7["tetes"], -20.0)
        avant = probabilites(s7, "Tu es nul.", "non_precise")
        apres = probabilites({**s7, "langue": notes, "part_du_sac": 0.5, "raisons_melangees": True}, "Tu es nul.", "non_precise")
        self.assertLess(max(p for n, p in apres.items() if n == "rouge" or _colore(n)), 0.01)
        reste = [n for n in avant if n != "rouge" and not _colore(n)]
        self.assertTrue(reste)
        self.assertEqual([avant[n] for n in reste], [apres[n] for n in reste])

    def test_seuil_entre_les_deux_egalites(self):
        seuil, haut, bas = milieu([0.9, 0.8, 0.6, 0.3, 0.2], [0.9, 0.4, 0.6, 0.5, 0.1], [1, 1, 1, 0, 0], 0.5)
        self.assertEqual((haut, bas), (0.3, 0.8))
        self.assertTrue(0.3 < seuil < 0.8)


JS = """
const fs = require("fs"), vm = require("vm");
global.window = global;
for (const f of ["lexiques.js", "modele.js", "modele-donnees.js"]) vm.runInThisContext(fs.readFileSync(process.argv[1] + "/" + f, "utf8"));
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0, "utf8")).map(([t, r, note]) => {
  const notes = Object.fromEntries(Object.keys(MOTMIROIR_MODELE.tetes).map((n, i) => [n, n === "rouge" ? note : note - (i % 5)]));
  const a = MotMiroir.analyser(MOTMIROIR_MODELE, t, r, { notes, part: 0.5, seuil: 0.33, seuil_non_precise: 0.237, raisons: 0.1 });
  return [a.teinte, a.criteres, a.familles, a.rouge.toFixed(9)];
})));
"""


class Navigateur(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node absent")
    def test_meme_melange_et_memes_seuils(self):
        s7 = charger_modele("app/modele-donnees.js")
        tetes = {n: {**{k: v for k, v in x.items() if k != "seuil_non_precise"}, "seuil": 0.1} if _colore(n) else x for n, x in s7["tetes"].items()}
        tetes["rouge"] = {**s7["tetes"]["rouge"], "seuil": 0.33, "seuil_non_precise": 0.237}
        cas = [(t, r, n) for t in ("Tu es nul.", "Merci pour ton aide !", "connard", "Il a dit : « tu es nul ».", "Tu arrives TOUJOURS en retard !!")
               for r in ("non_precise", "hierarchie") for n in (-6.0, -1.5, -0.8, 0.0, 4.0)]
        attendu = []
        for t, r, n in cas:
            notes = {x: n if x == "rouge" else n - i % 5 for i, x in enumerate(s7["tetes"])}
            a = analyser({**s7, "tetes": tetes, "langue": lambda t, r: notes, "part_du_sac": 0.5, "raisons_melangees": True}, t, r)
            attendu.append([a["teinte"], a["criteres"], a["familles"], f"{a['rouge']:.9f}"])
        r = subprocess.run(["node", "-e", JS, str(Path("app").resolve())], input=json.dumps(cas), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        self.assertEqual(json.loads(r.stdout), attendu)
        self.assertGreater(len({x[0] for x in attendu}), 1)


if __name__ == "__main__":
    unittest.main()
