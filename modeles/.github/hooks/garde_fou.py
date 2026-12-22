#!/usr/bin/env python3
"""Hook preToolUse : refuse quelques commandes destructrices.

Lit le format Copilot (toolName, toolArgs) et le format Claude Code
(tool_name, tool_input). Code 2 = refus, code 0 = pas d'avis.

C'est un filet contre les erreurs, pas une barrière de sécurité :
un script ou un alias peut le contourner.
"""

import json
import re
import sys

# « git », suivi d'éventuelles options globales (git -C dossier push...)
GIT = r"\bgit\s+(?:-[cC]\s+\S+\s+|--?[\w-]+(?:=\S+)?\s+)*"
# Reste de la même commande, sans franchir ; | & ni un retour à la ligne
SUITE = r"[^;&|\n]*"

REGLES = [
    (GIT + r"push\b" + SUITE + r"\s(?:--force\S*|-[a-zA-Z]*f[a-zA-Z]*)(?=\s|$)", "git push forcé"),
    (GIT + r"reset\b" + SUITE + r"\s--hard\b", "git reset --hard"),
    (GIT + r"clean\b" + SUITE + r"\s(?:--force\b|-[a-zA-Z]*f)", "git clean forcé"),
    (GIT + r"branch\b" + SUITE + r"\s-[a-zA-Z]*D", "suppression forcée d'une branche"),
    (r"\brm\b(?=" + SUITE + r"\s(?:-[a-zA-Z]*[rR]|--recursive\b))"
     r"(?=" + SUITE + r"\s(?:-[a-zA-Z]*f|--force\b))", "rm récursif et forcé"),
    (r"TEST_BLOCAGE", "commande de test"),
]

OUTIL_TERMINAL = re.compile(r"bash|shell|terminal|command", re.IGNORECASE)


def extraire_commande(entree):
    """Renvoie la commande de terminal, ou "" si l'outil n'en lance pas."""
    outil = str(entree.get("toolName") or entree.get("tool_name") or "")
    args = entree.get("toolArgs", entree.get("tool_input"))

    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return args if OUTIL_TERMINAL.search(outil) else ""

    if isinstance(args, dict):
        if isinstance(args.get("command"), str):
            return args["command"]
        if OUTIL_TERMINAL.search(outil):
            return "\n".join(v for v in args.values() if isinstance(v, str))
    return ""


def motif_de_refus(commande):
    """Renvoie la raison du refus, ou None."""
    for motif, raison in REGLES:
        if re.search(motif, commande):
            return raison
    return None


def refuser(raison):
    message = f"Bloqué par le garde-fou : {raison}."
    # ASCII seulement : évite les problèmes d'encodage sous Windows
    print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": message}))
    print(message.encode("ascii", "replace").decode(), file=sys.stderr)
    return 2


def main():
    try:
        entree = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        if not isinstance(entree, dict):
            raise ValueError("objet JSON attendu")
    except ValueError:
        return refuser("entrée illisible")

    raison = motif_de_refus(extraire_commande(entree))
    if raison:
        return refuser(raison)

    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
