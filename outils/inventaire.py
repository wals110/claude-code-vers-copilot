#!/usr/bin/env python3
"""Inventorie la configuration Claude Code d'un projet, en lecture seule.

Usage : python outils/inventaire.py [dossier_du_projet]

Affiche un tableau Markdown. Le script n'écrit rien, n'envoie rien et
n'affiche ni le contenu des fichiers ni les commandes des hooks.
"""

import json
import re
import sys
from pathlib import Path

IMPORT = re.compile(r"(?<![\w`])@[\w~./-]*[\w-]")
SYNTAXE_CLAUDE = re.compile(r"\$ARGUMENTS|\$\d\b|CLAUDE_[A-Z_]+|!`")
NOM_VALIDE = re.compile(r"[a-z0-9-]{1,64}")

EVENEMENTS = {
    "SessionStart": "sessionStart",
    "SessionEnd": "sessionEnd",
    "UserPromptSubmit": "userPromptSubmitted",
    "PreToolUse": "preToolUse",
    "PostToolUse": "postToolUse",
    "PostToolUseFailure": "postToolUseFailure",
    "PreCompact": "preCompact",
    "SubagentStart": "subagentStart",
    "SubagentStop": "subagentStop",
    "Stop": "agentStop",
    "Notification": "notification",
    "PermissionRequest": "permissionRequest",
}


def lire(chemin):
    return chemin.read_text(encoding="utf-8", errors="replace")


def fichiers(dossier, motif):
    return sorted(p for p in dossier.glob(motif) if p.is_file()) if dossier.is_dir() else []


def nom_declare(texte):
    entete = re.match(r"---\s*\n(.*?)\n---", texte, re.DOTALL)
    nom = re.search(r"^name:\s*(.+?)\s*$", entete.group(1), re.MULTILINE) if entete else None
    return nom.group(1).strip("\"'") if nom else None


def inventorier(racine):
    claude = racine / ".claude"
    lignes = []

    def ajouter(chemin, destination, note=""):
        lignes.append((chemin.relative_to(racine).as_posix(), destination, note))

    for chemin in (racine / "CLAUDE.md", claude / "CLAUDE.md", racine / "CLAUDE.local.md"):
        if chemin.is_file():
            texte = lire(chemin)
            imports = len(IMPORT.findall(texte))
            note = f"{len(texte.splitlines())} lignes"
            if imports:
                note += f", {imports} import(s) @ possible(s) à remplacer"
            if chemin.name == "CLAUDE.local.md":
                destination = "à garder hors de Git (lu par JetBrains)"
            else:
                destination = "JetBrains seul : à garder ; avec VS Code : AGENTS.md"
            ajouter(chemin, destination, note)

    for chemin in fichiers(claude / "rules", "**/*.md"):
        ajouter(chemin, f".github/instructions/{chemin.stem}.instructions.md", "ajouter applyTo")

    for chemin in fichiers(claude / "skills", "*/SKILL.md"):
        texte, dossier = lire(chemin), chemin.parent.name
        notes = []
        if not NOM_VALIDE.fullmatch(dossier):
            notes.append("nom de dossier non valide")
        if nom_declare(texte) != dossier:
            notes.append("name absent ou différent du dossier")
        if SYNTAXE_CLAUDE.search(texte):
            notes.append("syntaxe propre à Claude Code")
        ajouter(chemin, "à garder en place", ", ".join(notes))

    for chemin in fichiers(claude / "commands", "**/*.md"):
        note = "syntaxe propre à Claude Code" if SYNTAXE_CLAUDE.search(lire(chemin)) else ""
        ajouter(chemin, f".github/skills/{chemin.stem}/SKILL.md", note)

    for chemin in fichiers(claude / "agents", "**/*.md"):
        ajouter(chemin, f".github/agents/{chemin.stem}.agent.md", "réécrire tools et model")

    for nom in ("settings.json", "settings.local.json"):
        chemin = claude / nom
        if not chemin.is_file():
            continue
        try:
            reglages = json.loads(lire(chemin))
            if not isinstance(reglages, dict):
                raise ValueError
        except ValueError:
            ajouter(chemin, "à vérifier", "JSON illisible")
            continue
        for evenement, groupes in (reglages.get("hooks") or {}).items():
            nombre = sum(len(g.get("hooks", [])) for g in groupes if isinstance(g, dict))
            cible = EVENEMENTS.get(evenement, "équivalent à vérifier")
            ajouter(chemin, f".github/hooks/ ({cible})", f"{evenement} : {nombre} hook(s) à adapter")
        for type_regle in ("deny", "ask", "allow"):
            regles = (reglages.get("permissions") or {}).get(type_regle)
            if regles:
                ajouter(chemin, "réglages de l'IDE", f"permissions {type_regle} : {len(regles)} règle(s)")

    if (racine / ".mcp.json").is_file():
        ajouter(racine / ".mcp.json", "VS Code : à garder ; JetBrains : mcp.json du plugin",
                "vérifier l'absence de secrets")
    return lignes


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    racine = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not racine.is_dir():
        print(f"Dossier introuvable : {racine}", file=sys.stderr)
        return 1

    lignes = inventorier(racine)
    if not lignes:
        print("Aucune configuration Claude Code trouvée dans ce dossier.")
        return 0

    print("| Élément | Destination | À noter |\n|---|---|---|")
    for source, destination, note in lignes:
        print(f"| `{source}` | {destination} | {note} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
