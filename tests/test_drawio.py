"""Tests du skill diagramme-drawio. Lancement : python -m unittest discover tests"""

import base64
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

SKILL = Path(__file__).parents[1] / "modeles" / ".github" / "skills" / "diagramme-drawio"
sys.path.insert(0, str(SKILL / "scripts"))
import drawio  # noqa: E402


def lancer(*args):
    sortie, erreur = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreur):
        code = drawio.main([str(a) for a in args])
    return code, sortie.getvalue(), erreur.getvalue()


class TestDrawio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier = Path(tmp.name)

    def spec(self, **champs):
        base = {"noeuds": [{"id": "a", "label": "A & <B>"}, {"id": "b", "label": "Prêt ?", "type": "decision"}],
                "liens": [{"de": "a", "vers": "b", "label": "l'appelle"}]}
        chemin = self.dossier / "x.spec.json"
        chemin.write_text(json.dumps({**base, **champs}), encoding="utf-8")
        return chemin

    def test_exemples(self):
        for source in sorted((SKILL / "exemples").glob("*.json")):
            for suffixe in (".drawio", ".drawio.svg"):
                with self.subTest(source.name + suffixe):
                    cible = self.dossier / (source.stem + suffixe)
                    code, _, erreur = lancer("construire", source, cible)
                    self.assertEqual((code, erreur), (0, ""))
                    self.assertEqual(lancer("verifier", cible)[0], 0)
                    livre = source.with_name(cible.name)
                    self.assertEqual(cible.read_text("utf-8"), livre.read_text("utf-8"), "exemple à régénérer")

    def test_aucun_lien_ne_traverse_un_noeud(self):
        for source in sorted((SKILL / "exemples").glob("*.json")):
            spec = json.loads(source.read_text("utf-8"))
            if spec["type"] == "sequence":
                continue
            d = drawio.preparer(spec)
            for lien in d["liens"]:
                for p, q in zip(lien["points"], lien["points"][1:]):
                    for n in d["noeuds"]:
                        if n["id"] in (lien["de"], lien["vers"]):
                            continue
                        touche = (min(p[0], q[0]) < n["x"] + n["l"] and max(p[0], q[0]) > n["x"]
                                  and min(p[1], q[1]) < n["y"] + n["h"] and max(p[1], q[1]) > n["y"])
                        self.assertFalse(touche, f"{source.name} : {lien['de']} -> {lien['vers']} traverse {n['id']}")

    def test_refuse_d_ecraser(self):
        spec, cible = self.spec(), self.dossier / "x.drawio"
        self.assertEqual(lancer("construire", spec, cible)[0], 0)
        cible.write_text("retouche", encoding="utf-8")
        code, _, erreur = lancer("construire", spec, cible)
        self.assertEqual(code, 2)
        self.assertIn("existe déjà", erreur)
        self.assertEqual(cible.read_text("utf-8"), "retouche")
        self.assertEqual(lancer("construire", spec, cible, "--remplacer")[0], 0)

    def test_lire_restitue_les_textes(self):
        cible = self.dossier / "x.drawio.svg"
        lancer("construire", self.spec(), cible)
        _, sortie, _ = lancer("lire", cible)
        self.assertIn("A & <B> -> Prêt ? [l'appelle]", re.sub("\u00a0", " ", sortie))

    def test_lit_un_fichier_compresse(self):
        cible = self.dossier / "x.drawio"
        lancer("construire", self.spec(), cible)
        racine = ET.fromstring(cible.read_text("utf-8"))
        page = racine.find("diagram")
        modele = page.find("mxGraphModel")
        brut = urllib.parse.quote(ET.tostring(modele, encoding="unicode"), safe="").encode()
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        page.remove(modele)
        page.text = base64.b64encode(c.compress(brut) + c.flush()).decode()
        cible.write_text(ET.tostring(racine, encoding="unicode"), encoding="utf-8")
        self.assertEqual(lancer("verifier", cible)[0], 0)

    def test_erreurs_de_spec(self):
        cas = {
            "nœud inconnu": {"liens": [{"de": "a", "vers": "z"}]},
            "id en double": {"noeuds": [{"id": "a", "label": "A"}, {"id": "a", "label": "B"}]},
            "groupe inconnu": {"noeuds": [{"id": "a", "label": "A", "groupe": "g"}]},
            "theme inconnu": {"theme": "vert"},
            "liste non vide": {"noeuds": []},
        }
        for message, champs in cas.items():
            with self.subTest(message):
                code, _, erreur = lancer("construire", self.spec(**champs), self.dossier / "e.drawio")
                self.assertEqual(code, 2)
                self.assertIn(message, erreur)

    def test_verifier_detecte_les_problemes(self):
        cible = self.dossier / "x.drawio"
        lancer("construire", self.spec(), cible)
        cible.write_text(cible.read_text("utf-8").replace('target="n-b"', 'target="absent"'), encoding="utf-8")
        code, sortie, _ = lancer("verifier", cible)
        self.assertEqual(code, 1)
        self.assertIn("target inconnu", sortie)

    def test_nom_du_skill(self):
        entete = (SKILL / "SKILL.md").read_text("utf-8").split("---")[1]
        self.assertIn(f"name: {SKILL.name}\n", entete)
        self.assertLessEqual(len(re.search(r"description: (.+)", entete).group(1)), 1024)


if __name__ == "__main__":
    unittest.main()
