# 2. Skills, commandes et sous-agents

## Skills

Le format `SKILL.md` est un standard ouvert, partagé par Claude Code et Copilot. C'est la partie la plus simple à migrer.

| Portée | Claude Code | Copilot |
|---|---|---|
| Projet | `.claude/skills/` | `.github/skills/`, `.claude/skills/` ou `.agents/skills/` |
| Personnel | `~/.claude/skills/` | `~/.copilot/skills/` ou `~/.agents/skills/` |

**Skills du projet** : laissez-les dans `.claude/skills/` si vous voulez pouvoir revenir à Claude Code. Sinon, déplacez-les dans `.github/skills/`. Ne gardez pas les deux copies : le skill apparaîtrait en double.

**Skills personnels** : copiez-les.

```bash
# macOS / Linux
mkdir -p ~/.copilot/skills && cp -R ~/.claude/skills/. ~/.copilot/skills/
```

```powershell
# Windows
New-Item -ItemType Directory -Force "$HOME\.copilot\skills" | Out-Null
Copy-Item "$HOME\.claude\skills\*" "$HOME\.copilot\skills\" -Recurse
```

### Champs de l'en-tête

| Champ | Référence VS Code | Remarque |
|---|---|---|
| `name` | Oui | Minuscules, chiffres et tirets, 64 caractères au plus, **identique au nom du dossier** |
| `description` | Oui | Dit quand utiliser le skill : c'est elle qui le déclenche |
| `argument-hint` | Oui | Aide affichée dans la saisie |
| `disable-model-invocation` | Oui | `true` : le skill ne part que si vous l'appelez avec `/` |
| `user-invocable` | Oui | `false` : masqué du menu `/` |
| `context` | Oui | À tester |
| `allowed-tools` | Non listé | Ne comptez pas dessus pour restreindre les outils |

Un `name` invalide empêche le skill de se charger **sans message d'erreur**. C'est la première chose à vérifier quand un skill reste invisible.

### À relire dans le corps du skill

Ces éléments sont propres à Claude Code et ne figurent pas dans la référence VS Code des skills. Remplacez-les ou testez-les :

- `$ARGUMENTS`, `$1`, `$2` ;
- l'exécution de commandes à l'ouverture (``!`git status` ``) ;
- `${CLAUDE_SKILL_DIR}` et les autres variables `CLAUDE_*` ;
- les hooks déclarés dans l'en-tête ;
- les noms d'outils (`Read`, `Bash`, `Task`…).

Utilisez des chemins relatifs au dossier du skill pour les scripts et les fichiers joints.

Exemple complet, avec script et références : le [skill draw.io](../prompts/skill-drawio.md).

## Commandes → skills

Faites de chaque `.claude/commands/*.md` un skill à lancement manuel.

`.claude/commands/revue.md` devient `.github/skills/revue/SKILL.md` :

```markdown
---
name: revue
description: Relit les modifications en cours. À lancer à la main avant une pull request.
argument-hint: "[fichier ou dossier]"
disable-model-invocation: true
---
Relis les modifications non validées, ou la cible donnée par l'utilisateur.
1. ...
```

Pourquoi pas des *prompt files* (`.github/prompts/*.prompt.md`) ? Ils existent toujours, mais l'outil de migration de VS Code les convertit lui-même en skills pour le harnais Copilot. Autant créer directement des skills.

## Sous-agents

`.claude/agents/relecteur.md` devient `.github/agents/relecteur.agent.md` :

```markdown
---
name: relecteur
description: Relit du code sans le modifier
tools: ['read', 'search']
---
Vérifie l'exactitude, les cas limites et les tests manquants.
Donne des remarques concrètes, avec les fichiers concernés.
```

| Champ Claude Code | Côté Copilot |
|---|---|
| `name`, `description` | Conservés |
| `tools: Read, Grep, Bash` | À réécrire : les noms d'outils dépendent du harnais |
| `model: sonnet` | À remplacer par un nom de modèle visible dans votre IDE, ou à retirer |
| `permissionMode`, `memory`, `hooks` | Sans équivalent direct à supposer |

Les agents personnels vont dans `~/.copilot/agents/`.

Si un agent ne doit pas écrire, vérifiez-le : demandez-lui explicitement de modifier un fichier sur une branche de test et constatez qu'il ne peut pas.

Suite : [Hooks et permissions](3-hooks-permissions.md)
