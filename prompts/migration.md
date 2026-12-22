# Prompt de migration complète (JetBrains et VS Code)

> **JetBrains seul, ou instructions déjà en place ?** Utilisez plutôt le [prompt skills et hooks](skills-et-hooks.md) : `CLAUDE.md` n'a pas à être converti.

À coller dans Copilot, en **mode agent**, sur une branche dédiée. Relisez chaque diff avant de valider.

```text
Migre la configuration Claude Code de ce dépôt vers GitHub Copilot.
Cible : JetBrains et VS Code (harnais Copilot), sans Copilot CLI.

ÉTAPE 1 - INVENTAIRE, SANS RIEN MODIFIER
Lis CLAUDE.md et ses imports @, .claude/rules, .claude/skills,
.claude/commands, .claude/agents, .claude/settings.json (hooks et
permissions) et .mcp.json.
Présente un tableau : élément | rôle | destination | repris tel quel,
à adapter ou sans équivalent | risque.
Puis arrête-toi et attends ma validation.

ÉTAPE 2 - INSTRUCTIONS
- Crée AGENTS.md à partir de CLAUDE.md.
- Prépare CLAUDE.md.nouveau, qui contient une seule ligne : @AGENTS.md
  Je remplacerai CLAUDE.md moi-même après relecture.
- Ne crée pas .github/copilot-instructions.md.
- Garde ma méthodologie et mes règles, sans en inventer.
- Garde-le court : les procédures en plusieurs étapes deviennent
  des skills.
- Remplace les imports @ par le contenu utile ou par un skill.
- Retire les noms d'outils et les commandes propres à Claude Code.
- Convertis .claude/rules en .github/instructions/*.instructions.md,
  avec applyTo.

ÉTAPE 3 - SKILLS ET AGENTS
- Laisse les skills du projet dans .claude/skills, sans les dupliquer.
  Signale ceux qui utilisent des syntaxes propres à Claude Code.
- Transforme chaque commande en skill dans .github/skills/<nom>/SKILL.md,
  avec disable-model-invocation: true. Le champ name doit être
  identique au nom du dossier.
- Convertis les agents en .github/agents/<nom>.agent.md. N'utilise que
  des noms d'outils que tu peux vérifier dans cet environnement.

ÉTAPE 4 - HOOKS
Pour chaque hook, un par un :
- indique l'événement équivalent ;
- adapte le script : toolName et toolArgs au lieu de tool_name et
  tool_input, format de la réponse, codes de sortie ;
- crée la configuration sous le nom .github/hooks/<nom>.json.disabled ;
- écris un test qui doit bloquer et un test qui doit passer.
N'active aucun hook : je le ferai après avoir relu les tests.

ÉTAPE 5 - BILAN
Liste ce qui est migré, ce qui ne l'est pas, les permissions à refaire
dans les réglages de l'IDE et les tests manuels à faire dans JetBrains
et dans VS Code.

RÈGLES
- Ne supprime et ne modifie rien dans .claude/ ni dans CLAUDE.md.
- N'écris aucun secret, jeton ou mot de passe.
- Ne fais ni commit ni push.
- Si tu n'es pas sûr d'une fonctionnalité Copilot, dis-le au lieu
  de l'inventer.
```
