# 1. Instructions : du `CLAUDE.md` à Copilot

## Quel fichier choisir ?

| Fichier | VS Code (agent Copilot) | JetBrains | Claude Code |
|---|---|---|---|
| `AGENTS.md` | Oui | Oui, case à cocher | Via `@AGENTS.md` dans `CLAUDE.md` |
| `CLAUDE.md` | **Non** | Oui, case à cocher | Oui |
| `.github/copilot-instructions.md` | Oui | Oui | Non |
| `.github/instructions/*.instructions.md` | Oui | Oui | Non |

Dans JetBrains, les cases se trouvent dans **Settings > Tools > GitHub Copilot > Customizations** : « Use AGENTS.md file » et « Use CLAUDE.md file » (qui couvre aussi `CLAUDE.local.md`). Elles ont été constatées dans une version de décembre 2026. Si vous ne les voyez pas, mettez le plugin à jour.

## Vous n'utilisez que JetBrains ?

Ne convertissez rien : gardez `CLAUDE.md`, vérifiez que sa case est cochée et passez au [test](#vérifier-que-le-fichier-est-lu).

## Vous utilisez JetBrains et VS Code ?

**Recommandation : un seul contenu, dans `AGENTS.md`.**

1. Renommez `CLAUDE.md` en `AGENTS.md` : `git mv CLAUDE.md AGENTS.md`
2. Créez un nouveau `CLAUDE.md` qui contient une seule ligne :

   ```markdown
   @AGENTS.md
   ```

Vous n'avez qu'un fichier à maintenir, et Claude Code ou l'agent Claude continuent de fonctionner.

Points d'attention :

- N'ajoutez pas le même contenu dans `.github/copilot-instructions.md`. Copilot combine les fichiers d'instructions sans ordre de priorité général : deux versions qui divergent donnent un comportement imprévisible.
- Si JetBrains suit l'import `@AGENTS.md`, les règles peuvent être chargées deux fois. Dans ce cas, décochez « Use CLAUDE.md file ».
- Ces cases sont des réglages de l'IDE : prévenez vos collègues, elles ne sont peut-être pas cochées chez eux.
- N'activez les options « nested » (expérimentales) que si vous avez des fichiers d'instructions dans des sous-dossiers.

Si `AGENTS.md` n'est pas pris en compte chez vous, repliez-vous sur `.github/copilot-instructions.md`, documenté dans les deux IDE.

## Trier avant de copier

Un `CLAUDE.md` mûri pendant des mois mélange souvent quatre choses. Séparez-les :

| Contenu | Destination |
|---|---|
| Règles valables pour chaque demande (stack, conventions, interdits) | `AGENTS.md` |
| Règles propres à certains fichiers (tests, SQL, notebooks) | `.github/instructions/` |
| Procédures en plusieurs étapes (livrer, relire, analyser un jeu de données) | Un skill par procédure |
| Contrôles qui ne doivent jamais échouer | Hook, pre-commit ou CI |

Une instruction oriente le modèle, elle ne le contraint pas. « Ne jamais pousser sur `main` » dans un fichier d'instructions n'est pas une protection : c'est la protection de branche qui en est une.

## Ce qu'il faut réécrire

- **Imports `@fichier`** : leur prise en charge est documentée pour Copilot CLI, pas pour les IDE. Dans `AGENTS.md`, copiez le contenu utile, ou faites-en un skill. Un lien Markdown vers un fichier ne garantit pas que son contenu soit envoyé à chaque demande.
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
