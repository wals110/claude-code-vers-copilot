# 1. Instructions : du `CLAUDE.md` à Copilot

## Quel fichier choisir ?

| Fichier | VS Code (harnais Copilot) | JetBrains |
|---|---|---|
| `.github/copilot-instructions.md` | Oui | Oui |
| `.github/instructions/*.instructions.md` | Oui | Oui |
| `AGENTS.md` | Oui | Annoncé en mars 2026, absent du tableau de référence |
| `CLAUDE.md` | Non | Annoncé en mars 2026, absent du tableau de référence |

**Recommandation : `.github/copilot-instructions.md`.** C'est le seul fichier général documenté dans les deux IDE.

Évitez de dupliquer le même contenu dans `AGENTS.md`, `CLAUDE.md` et `copilot-instructions.md`. Copilot combine les fichiers d'instructions applicables, sans ordre de priorité général entre eux : deux versions qui divergent donnent un comportement imprévisible.

## Trier avant de copier

Un `CLAUDE.md` mûri pendant des mois mélange souvent quatre choses. Séparez-les :

| Contenu | Destination |
|---|---|
| Règles valables pour chaque demande (stack, conventions, interdits) | `.github/copilot-instructions.md` |
| Règles propres à certains fichiers (tests, SQL, notebooks) | `.github/instructions/` |
| Procédures en plusieurs étapes (livrer, relire, analyser un jeu de données) | Un skill par procédure |
| Contrôles qui ne doivent jamais échouer | Hook, pre-commit ou CI |

Une instruction oriente le modèle, elle ne le contraint pas. « Ne jamais pousser sur `main` » dans un fichier d'instructions n'est pas une protection : c'est la protection de branche qui en est une.

## Ce qu'il faut réécrire

- **Imports `@fichier`** : leur prise en charge est documentée pour Copilot CLI, pas pour les IDE. Copiez le contenu utile, ou faites-en un skill. Un lien Markdown vers un fichier ne garantit pas que son contenu soit envoyé à chaque demande.
- **Noms d'outils de Claude Code** (`Read`, `Edit`, `Bash`, `Task`…) : décrivez l'action (« lis le fichier », « lance les tests ») plutôt que l'outil.
- **Commandes propres à Claude Code** (`/compact`, `/clear`, mode plan, etc.) : retirez-les ou remplacez-les par l'équivalent de l'IDE.
- **Chemins `.claude/...`** : mettez-les à jour si vous déplacez les fichiers.

## Instructions ciblées

`.claude/rules/tests.md` :

```markdown
---
paths:
  - "tests/**/*.py"
---
Utilise pytest et des fixtures explicites.
```

devient `.github/instructions/tests.instructions.md` :

```markdown
---
description: Conventions pour les tests Python
applyTo: "tests/**/*.py"
---
Utilise pytest et des fixtures explicites.
```

`applyTo` accepte plusieurs motifs séparés par des virgules. Il n'a pas de valeur par défaut : sans lui, la règle ne s'applique pas automatiquement.

## Vérifier que le fichier est lu

Ajoutez temporairement une règle facile à repérer :

```markdown
Termine chaque réponse par « instructions chargées ».
```

Ouvrez une **nouvelle** conversation dans chaque IDE et posez une question banale. Si la phrase n'apparaît pas, le fichier n'est pas pris en compte. Retirez la règle ensuite.

Suite : [Skills, commandes et sous-agents](2-skills-commandes-agents.md)
