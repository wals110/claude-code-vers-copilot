"""Tests du hook d'exemple. Lancement : python -m unittest discover tests"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).parents[1] / "modeles" / ".github" / "hooks" / "garde_fou.py"

A_BLOQUER = [
    "git push --force",
    "git push -f origin main",
    "git push origin main --force-with-lease",
    "git -C projet push --force",
    "git reset --hard HEAD~1",
    "git clean -fd",
    "git clean -xdf",
    "git branch -D essai",
    "rm -rf build",
    "rm -r -f build",
    "rm --recursive --force build",
    "cd src && rm -fr build",
    "echo TEST_BLOCAGE",
]

A_LAISSER_PASSER = [
    "git status",
    "git push origin main",
    "git push origin ma-feature",
    "git push origin fix-force",
    "git reset --soft HEAD~1",
    "git clean -n",
    "git branch -d essai",
    "rm fichier.txt",
    "rm -r build",
    "git push origin main; grep -f motifs.txt journal.log",
    "pytest -q",
]


def lancer(entree):
    texte = entree if isinstance(entree, str) else json.dumps(entree)
    return subprocess.run(
        [sys.executable, str(HOOK)], input=texte, capture_output=True, text=True
    )


class TestGardeFou(unittest.TestCase):
    def test_commandes_bloquees(self):
        for commande in A_BLOQUER:
            with self.subTest(commande):
                r = lancer({"toolName": "bash", "toolArgs": {"command": commande}})
                self.assertEqual(r.returncode, 2)
                self.assertEqual(json.loads(r.stdout)["permissionDecision"], "deny")

    def test_commandes_autorisees(self):
        for commande in A_LAISSER_PASSER:
            with self.subTest(commande):
                r = lancer({"toolName": "bash", "toolArgs": {"command": commande}})
                self.assertEqual(r.returncode, 0)
                self.assertEqual(json.loads(r.stdout), {})

    def test_arguments_en_chaine_json(self):
        args = json.dumps({"command": "git reset --hard"})
        self.assertEqual(lancer({"toolName": "bash", "toolArgs": args}).returncode, 2)

    def test_format_claude_code(self):
        entree = {"tool_name": "Bash", "tool_input": {"command": "git reset --hard"}}
        self.assertEqual(lancer(entree).returncode, 2)

    def test_edition_de_fichier_non_concernee(self):
        entree = {"toolName": "edit", "toolArgs": {"path": "a.md", "new_str": "rm -rf build"}}
        self.assertEqual(lancer(entree).returncode, 0)

    def test_entree_illisible_refusee(self):
        for texte in ("", "pas du json", "[]"):
            with self.subTest(texte):
                self.assertEqual(lancer(texte).returncode, 2)


if __name__ == "__main__":
    unittest.main()
