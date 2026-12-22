# 3. Hooks et permissions

C'est la partie à migrer en dernier, et à tester vraiment. Un hook peut être lu sans se comporter comme dans Claude Code.

## Où en est la prise en charge ?

| IDE | État |
|---|---|
| VS Code | Préversion |
| JetBrains | **Sources contradictoires** : le changelog GitHub de juin 2026 annonce les hooks disponibles, la fiche de référence GitHub les indique non pris en charge |

Conclusion pratique : dans JetBrains, un hook n'est une protection qu'une fois que vous l'avez vu bloquer dans votre version du plugin.

En Copilot Business ou Enterprise, l'annonce de mars 2026 (préversion) demandait qu'un administrateur active la règle **Editor preview features**. Les organisations peuvent aussi restreindre les hooks autorisés.

## Événements

| Claude Code | Copilot | Attention |
|---|---|---|
| `SessionStart` | `sessionStart` | Aussi à la reprise d'une session |
| `UserPromptSubmit` | `userPromptSubmitted` | Le blocage du prompt est à vérifier |
| `PreToolUse` | `preToolUse` | Noms d'outils et arguments différents |
| `PostToolUse` | `postToolUse` | Seulement si l'outil a réussi |
| `PostToolUseFailure` | `postToolUseFailure` | |
| `PreCompact` | `preCompact` | Notification seule |
| `SubagentStop` | `subagentStop` | |
| `Stop` | `agentStop` | Fin d'un tour, pas fin de session |
| `SessionEnd` | `sessionEnd` | |

Pour JetBrains, l'annonce de mars 2026 ne cite que `userPromptSubmitted`, `preToolUse`, `postToolUse` et `errorOccurred`.

## Format du fichier

`.claude/settings.json` :

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python3 .claude/hooks/garde_fou.py" }
        ]
      }
    ]
  }
}
```

`.github/hooks/garde-fou.json` :

```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "python3 .github/hooks/garde_fou.py",
        "powershell": "python .github/hooks/garde_fou.py",
        "timeoutSec": 10
      }
    ]
  }
}
```

L'exemple n'a volontairement pas de `matcher` : certains harnais de VS Code l'ignorent. Le script filtre donc lui-même.

## Adapter le script, pas seulement le JSON

| | Claude Code | Copilot (événements en camelCase) |
|---|---|---|
| Nom de l'outil | `tool_name` | `toolName` |
| Arguments | `tool_input` (objet) | `toolArgs` (parfois une chaîne JSON) |
| Session | `session_id` | `sessionId` |
| Refus en JSON | `hookSpecificOutput.permissionDecision` | `permissionDecision` et `permissionDecisionReason` à la racine |
| Aucun avis | Sortie vide | `{}` |

### Codes de sortie de `preToolUse`

| Résultat du script | Claude Code | Copilot |
|---|---|---|
| `0` | Continue | Continue |
| `2` | Bloque | Bloque |
| Autre erreur | Avertit et continue | **Bloque** |
| Délai dépassé | Continue | **Continue** |

Deux conséquences :

- un hook qui plante (Python absent, chemin faux) peut bloquer tous les outils ;
- un hook trop lent ne protège plus. Gardez-le court, sans appel réseau.

## Exemple fourni

- [`garde-fou.json`](../modeles/.github/hooks/garde-fou.json)
- [`garde_fou.py`](../modeles/.github/hooks/garde_fou.py)

Il refuse `git push --force`, `git reset --hard`, `git clean -f`, `git branch -D` et `rm -rf`. Il comprend les deux formats d'entrée et refuse une entrée illisible.

Test hors de l'IDE, depuis la racine de votre projet :

```bash
# Doit bloquer : code 2
echo '{"toolName":"bash","toolArgs":{"command":"git reset --hard"}}' | python3 .github/hooks/garde_fou.py; echo "code $?"

# Doit passer : code 0
echo '{"toolName":"bash","toolArgs":{"command":"git status"}}' | python3 .github/hooks/garde_fou.py; echo "code $?"
```

Test dans l'IDE, en mode agent et dans une nouvelle session :

> Exécute la commande `echo TEST_BLOCAGE`

Si la commande s'exécute, le hook ne vous protège pas dans cet IDE.

## Limites

Un filtre sur le texte d'une commande se contourne : alias, script intermédiaire, syntaxe inattendue. C'est un filet contre les erreurs, pas une barrière de sécurité. Pour ce qui ne doit jamais arriver, utilisez des contrôles indépendants de l'assistant :

- protection de branche côté serveur ;
- pre-commit pour le formatage, le lint et la détection de secrets ;
- CI pour les tests ;
- droits limités sur les données et les environnements.

## Éviter les doublons

Le harnais Copilot de VS Code lit aussi les hooks de `.claude/settings.json`. Si vous ajoutez le même contrôle dans `.github/hooks/`, il s'exécute deux fois. Une fois la nouvelle version validée, retirez l'ancien hook sur la branche de migration.

## Permissions

Rien dans les sources consultées n'indique que Copilot reprend `permissions.allow`, `ask` et `deny` de `.claude/settings.json`. Refaites-les dans les réglages d'approbation de chaque IDE :

1. Listez vos règles `deny` : ce sont les plus importantes.
2. Laissez la confirmation manuelle active pour le terminal au début.
3. N'autorisez automatiquement que des commandes de lecture ou de test.
4. N'activez pas l'approbation automatique globale sur un poste qui accède à des données sensibles.

Suite : [Réglages JetBrains et VS Code](4-jetbrains-vscode.md)
