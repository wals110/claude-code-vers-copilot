# Migrer de Claude Code vers GitHub Copilot

Guide pratique pour reprendre sa méthodologie Claude Code (`CLAUDE.md`, skills, commandes, sous-agents, hooks) dans GitHub Copilot, avec **JetBrains** et **VS Code**, **sans Copilot CLI**.

> Vérifié le 22 décembre 2026. Copilot évolue vite : en cas de doute, consultez les [sources](docs/6-sources.md).

## L'idée à retenir

Choisir un modèle Claude dans Copilot ne redonne pas Claude Code. Le **modèle** répond ; le **harnais** décide quels fichiers sont lus, quels outils existent et quand les hooks se déclenchent. C'est le harnais qui change, donc c'est la configuration qu'il faut migrer.

Bonne nouvelle : le contenu (règles, méthode, procédures) se garde. Ce sont surtout les emplacements et les hooks qui changent.

## Commencez par là

Copilot propose aussi un **agent Claude**, distinct des modèles Claude, qui lit `CLAUDE.md` et `.claude/`. S'il est autorisé chez vous, vous pouvez éviter une grande partie de la migration : [vérifiez-le d'abord](docs/0-agent-claude.md).

La suite du guide s'adresse à ceux qui utilisent l'agent Copilot.

## Table de correspondance

| Claude Code | GitHub Copilot (JetBrains + VS Code) | Effort |
|---|---|---|
| `CLAUDE.md` | JetBrains seul : **rien à faire**. Avec VS Code : `AGENTS.md`, plus un `CLAUDE.md` d'une ligne (`@AGENTS.md`) | Nul à faible |
| `~/.claude/CLAUDE.md` | `~/.copilot/copilot-instructions.md` (VS Code) ; bouton **Global** des réglages Customizations (JetBrains) | Faible |
| `.claude/rules/*.md` | `.github/instructions/*.instructions.md` | Faible |
| `.claude/skills/` | `.claude/skills/` est reconnu ; `.github/skills/` est l'emplacement natif | Faible |
| `~/.claude/skills/` | `~/.copilot/skills/` | Faible |
| `.claude/commands/*.md` | Un skill par commande | Moyen |
| `.claude/agents/*.md` | `.github/agents/*.agent.md` | Moyen |
| Hooks de `.claude/settings.json` | `.github/hooks/*.json` + scripts adaptés | **Élevé** |
| `permissions` de `settings.json` | À refaire dans les réglages d'approbation de l'IDE | Moyen |
| Serveurs MCP | `.mcp.json` à la racine (VS Code) ; `mcp.json` du plugin (JetBrains) | Moyen |

## Démarrage rapide

Travaillez sur une **branche** d'un projet pilote et ne supprimez rien dans `.claude/`.

### Parcours A : JetBrains seul

**`CLAUDE.md` est déjà lu : ne le convertissez pas et ne créez pas d'`AGENTS.md`.**

1. Dans **Settings > Tools > GitHub Copilot > Customizations**, vérifiez que « Use CLAUDE.md file » est coché.
2. Vérifiez qu'il est lu avec la [phrase témoin](docs/1-instructions.md#vérifier-que-le-fichier-est-lu).
3. Donnez à Copilot le [prompt skills et hooks](prompts/skills-et-hooks.md), avec l'ouverture A.
4. Migrez un skill, puis un hook, en testant chacun.
5. Validez avec la [checklist](docs/5-checklist.md).

### Parcours B : JetBrains et VS Code

L'agent Copilot de VS Code ne lit pas `CLAUDE.md`. Il faut donc un fichier commun.

1. Vérifiez si l'[agent Claude](docs/0-agent-claude.md) est disponible dans VS Code. Si oui, cette conversion est peut-être inutile.
2. Déplacez le contenu de `CLAUDE.md` dans `AGENTS.md`, puis réduisez `CLAUDE.md` à `@AGENTS.md` ([méthode](docs/1-instructions.md), [modèle](modeles/AGENTS.md)).
3. Vérifiez la phrase témoin dans les deux IDE.
4. Donnez à Copilot le [prompt skills et hooks](prompts/skills-et-hooks.md), avec l'ouverture B.
5. Validez avec la [checklist](docs/5-checklist.md).

### Outils

- **Inventaire local**, en lecture seule :
  ```bash
  python outils/inventaire.py /chemin/vers/le/projet
  ```
- **[Prompt de migration complète](prompts/migration.md)**, pour le parcours B, si vous préférez confier aussi les instructions à Copilot.

## Bonus : un skill draw.io pour Copilot

![Exemple de diagramme](modeles/.github/skills/diagramme-drawio/exemples/architecture.drawio.svg)

Demandez un schéma à Copilot et obtenez un fichier modifiable dans draw.io : architecture, processus ou séquence d'appels. Sans installation ni accès réseau.

- [Installer le skill et prompt de mise en place](prompts/skill-drawio.md)
- [Contenu du skill](modeles/.github/skills/diagramme-drawio/SKILL.md)

## Le guide

0. [Avant de migrer : l'agent Claude est-il disponible ?](docs/0-agent-claude.md)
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
prompts/    prompts à donner à Copilot
outils/     script d'inventaire (Python standard, sans dépendance)
tests/      tests du hook et du skill draw.io
```

Les modèles sont rangés dans `modeles/` : ils n'ont aucun effet sur votre projet tant que vous ne les y copiez pas.

## Confidentialité

Ce dépôt est public et ne contient que des exemples génériques. N'y poussez jamais un vrai `CLAUDE.md` professionnel, un nom de projet interne, une URL interne ou un secret. Votre configuration réelle reste dans le dépôt de votre entreprise.
