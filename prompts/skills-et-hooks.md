# Prompt : skills, commandes et hooks

À utiliser quand vos instructions sont déjà lues par Copilot. Si ce n'est pas vérifié, faites d'abord le [test de la phrase témoin](../docs/1-instructions.md#vérifier-que-le-fichier-est-lu).

Collez **une ouverture, puis la suite commune**, dans Copilot en mode **Agent**, sur une branche dédiée. Adaptez « sous Windows » si besoin.

## Ouverture A : JetBrains seul

```text
Je passe de Claude Code à GitHub Copilot, dans JetBrains,
sous Windows, sans Copilot CLI. Mes instructions restent dans
CLAUDE.md, que JetBrains lit déjà : n'y touche pas et ne crée
pas d'AGENTS.md.
Occupe-toi seulement des skills, des commandes et des hooks.
```

## Ouverture B : JetBrains et VS Code

```text
Je passe de Claude Code à GitHub Copilot, dans JetBrains et VS Code,
sous Windows, sans Copilot CLI. Mes instructions sont déjà migrées
dans AGENTS.md : n'y touche pas.
Occupe-toi seulement des skills, des commandes et des hooks.
```

## Suite commune

```text
ÉTAPE 1 - INVENTAIRE, SANS RIEN MODIFIER
Lis .claude/skills, .claude/commands, .claude/settings.json,
.claude/settings.local.json et les scripts appelés par les hooks.
Présente deux tableaux :
1. Skills et commandes : nom | rôle | compatible tel quel ? |
   ce qui est propre à Claude Code | action proposée
2. Hooks : événement | rôle | script | équivalent Copilot |
   ce qu'il faut adapter | risque
Dis aussi quels skills tu détectes toi-même dans cette session.
Propose ensuite UN skill et UN hook simples pour commencer.
Puis arrête-toi et attends ma validation.

ÉTAPE 2 - APRÈS MA VALIDATION, UN ÉLÉMENT À LA FOIS
- Skill : laisse-le dans .claude/skills, sans créer de copie.
  Montre-moi les changements nécessaires avant de les faire.
- Commande : crée .github/skills/<nom>/SKILL.md, avec un name
  identique au dossier et disable-model-invocation: true.
- Hook : crée .github/hooks/<nom>.json.disabled et une copie adaptée
  du script (toolName, toolArgs, codes de sortie, PowerShell).
  Donne-moi un test qui doit bloquer et un test qui doit passer.
  Ne l'active pas.

RÈGLES
- Ne supprime rien et ne modifie pas .claude/settings.json.
- Ne fais ni commit ni push. N'affiche aucun secret.
- Si tu n'es pas sûr qu'une fonction existe dans Copilot, écris
  « à tester » au lieu de l'affirmer.
```

## Vérifier le résultat

La réponse de Copilot n'est pas une preuve : il peut affirmer qu'un hook fonctionne alors qu'il n'est pas chargé.

- **Skill** : il apparaît en tapant `/` dans le chat et suit bien ses étapes.
- **Hook** : retirez `.disabled`, ouvrez une nouvelle session et constatez qu'il bloque la commande de test, dans chaque IDE utilisé.
