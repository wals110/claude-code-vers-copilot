# Migrer de Claude Code vers GitHub Copilot

Guide pratique pour reprendre sa méthodologie Claude Code (`CLAUDE.md`, skills, commandes, sous-agents, hooks) dans GitHub Copilot, avec **JetBrains** et **VS Code**, **sans Copilot CLI**.

> Vérifié le 22 décembre 2026. Copilot évolue vite : en cas de doute, consultez les [sources](docs/6-sources.md).

## L'idée à retenir

Choisir un modèle Claude dans Copilot ne redonne pas Claude Code. Le **modèle** répond ; le **harnais** décide quels fichiers sont lus, quels outils existent et quand les hooks se déclenchent. C'est le harnais qui change, donc c'est la configuration qu'il faut migrer.

Bonne nouvelle : le contenu (règles, méthode, procédures) se garde. Ce sont surtout les emplacements et les hooks qui changent.

## Table de correspondance

| Claude Code | GitHub Copilot (JetBrains + VS Code) | Effort |
|---|---|---|
| `CLAUDE.md` | `.github/copilot-instructions.md` | Faible |
| `~/.claude/CLAUDE.md` | `~/.copilot/copilot-instructions.md` (VS Code) ; instructions globales dans les réglages du plugin (JetBrains) | Faible |
| `.claude/rules/*.md` | `.github/instructions/*.instructions.md` | Faible |
| `.claude/skills/` | `.claude/skills/` est reconnu ; `.github/skills/` est l'emplacement natif | Faible |
| `~/.claude/skills/` | `~/.copilot/skills/` | Faible |
| `.claude/commands/*.md` | Un skill par commande | Moyen |
| `.claude/agents/*.md` | `.github/agents/*.agent.md` | Moyen |
| Hooks de `.claude/settings.json` | `.github/hooks/*.json` + scripts adaptés | **Élevé** |
| `permissions` de `settings.json` | À refaire dans les réglages d'approbation de l'IDE | Moyen |
| Serveurs MCP | `.mcp.json` à la racine (VS Code) ; `mcp.json` du plugin (JetBrains) | Moyen |

## Démarrage rapide

1. **Créez une branche** sur un projet pilote. Ne supprimez rien dans `.claude/`.
2. **Faites l'inventaire** de l'existant (le script lit seulement, il ne modifie rien) :
   ```bash
   python outils/inventaire.py /chemin/vers/le/projet
   ```
3. **Migrez les instructions** : partez du [modèle](modeles/.github/copilot-instructions.md).
4. **Migrez un seul skill**, puis testez-le dans les deux IDE.
5. **Migrez les hooks en dernier**, un par un, avec un test qui doit bloquer et un test qui doit passer.
6. **Validez** avec la [checklist](docs/5-checklist.md).

Pour déléguer une partie du travail à Copilot, utilisez le [prompt de migration](prompts/migration.md) en mode agent.

## Le guide

1. [Instructions : du `CLAUDE.md` à Copilot](docs/1-instructions.md)
2. [Skills, commandes et sous-agents](docs/2-skills-commandes-agents.md)
3. [Hooks et permissions](docs/3-hooks-permissions.md)
4. [Réglages JetBrains et VS Code](docs/4-jetbrains-vscode.md)
5. [Checklist de validation](docs/5-checklist.md)
6. [Sources et points incertains](docs/6-sources.md)

## Contenu du dépôt

```text
docs/       le guide détaillé
modeles/    fichiers à copier dans votre projet
prompts/    prompt de migration à donner à Copilot
outils/     script d'inventaire (Python standard, sans dépendance)
tests/      tests du hook d'exemple
```

Les modèles sont rangés dans `modeles/` et non à la racine : ils ne s'activent donc pas tant que vous ne les copiez pas dans votre projet.

## Confidentialité

Ce dépôt est public et ne contient que des exemples génériques. N'y poussez jamais un vrai `CLAUDE.md` professionnel, un nom de projet interne, une URL interne ou un secret. Votre configuration réelle reste dans le dépôt de votre entreprise.
