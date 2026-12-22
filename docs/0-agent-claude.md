# 0. Avant de migrer : l'agent Claude est-il disponible ?

Copilot peut faire tourner l'agent Claude lui-même, et pas seulement un modèle Claude. S'il est autorisé chez vous, une grande partie de la migration devient inutile.

## Modèle Claude ou agent Claude ?

| Choix dans l'IDE | Harnais utilisé | Configuration lue |
|---|---|---|
| Agent **Copilot** + modèle Claude | Copilot | `AGENTS.md` et `.github/` ; JetBrains lit aussi `CLAUDE.md` |
| Agent **Claude** | Celui d'Anthropic | `CLAUDE.md`, `.claude/rules/`, `.claude/skills/` |

## Selon l'IDE

| | VS Code | JetBrains |
|---|---|---|
| Statut | Intégré | Préversion publique depuis juin 2026 |
| Claude Code à installer | Non mentionné dans la page consultée | **Oui**, l'exécutable `claude` doit être sur le poste |
| Facturation | Abonnement Copilot, ou clé d'API | Crédits Copilot affichés par tour |
| Activation | Active par défaut, sauf réglages d'entreprise | Réglages Copilot, partie **Chat** : activer Claude Code et indiquer son chemin |

**Si Claude Code a été retiré de votre poste, l'option JetBrains n'est donc pas utilisable telle quelle.** Ne le réinstallez pas sans l'accord de votre entreprise. VS Code reste alors la piste à vérifier.

## Vérifier en deux minutes

1. Ouvrez une nouvelle session de chat Copilot.
2. Cherchez **Claude** dans le choix de l'**agent**, et non dans la liste des modèles.
3. S'il apparaît, ouvrez un projet pilote et testez la phrase témoin décrite dans [Instructions](1-instructions.md#vérifier-que-le-fichier-est-lu).
4. Testez aussi un skill, puis un hook qui doit bloquer. Ne supposez pas que les hooks fonctionnent à l'identique.

## S'il n'apparaît pas

Quand des réglages Copilot gérés par l'entreprise s'appliquent, l'agent Claude est désactivé par défaut. Seul un administrateur peut l'autoriser :

- **VS Code 1.147 ou plus récent** : clé `vscode.allowedHarnesses`, dans des réglages gérés par fichier ou par MDM.

  ```json
  {
    "vscode": {
      "allowedHarnesses": ["claude"]
    }
  }
  ```

- **JetBrains** : une réponse dans le [suivi public du plugin](https://github.com/microsoft/copilot-intellij-feedback/issues/2259) cite la règle locale `thirdPartyAgentHarness.allowWithManagedSettings`. À confirmer avec la documentation de votre version.
- **Dans les deux cas** : la règle **Editor preview features** doit être active.

Ces réglages se demandent, ils ne se contournent pas.

## Ce que l'administrateur doit savoir

- Dans VS Code, les sessions Claude ne suivent pas les contrôles gérés de Copilot : permissions, bac à sable, MCP et plugins.
- Dans JetBrains, l'annonce de juin 2026 précise que l'agent Claude approuve automatiquement les modifications et les appels d'outils. Vérifiez si votre version permet désormais de régler ces permissions.

Travaillez donc sur une branche, sans accès à des données ou à des environnements sensibles.

## Modèle de message pour l'IT

```text
Bonjour,

J'utilisais Claude Code et je passe à GitHub Copilot. Copilot propose
un agent Claude intégré à VS Code, utilisable avec notre abonnement
Copilot. Il me permettrait de garder ma configuration actuelle.

Est-il autorisé chez nous ? Sinon, est-ce envisageable ?
- Réglage VS Code (1.147 ou plus) : vscode.allowedHarnesses, avec "claude"
- Règle GitHub : Editor preview features
- À noter : cet agent n'applique pas les contrôles gérés de Copilot
  (permissions, bac à sable, MCP, plugins).
Documentation :
https://code.visualstudio.com/docs/enterprise/manage-ai-settings

L'équivalent JetBrains demande que Claude Code soit installé sur le
poste. Est-ce possible ?

Merci d'avance
```

## Et les proxys vers Copilot ?

Des projets communautaires redirigent Claude Code vers les modèles de Copilot. Ce guide ne les recommande pas en entreprise : `copilot-api`, par exemple, repose sur de la rétro-ingénierie, n'est pas pris en charge par GitHub et ses auteurs signalent un risque de restriction du compte. Votre code passerait aussi par un outil non validé.

## Décider

| Situation | Que faire |
|---|---|
| Agent Claude disponible dans vos deux IDE | Gardez `.claude/`, testez, ne migrez que ce qui manque |
| Disponible dans VS Code seulement | Gardez `.claude/`. JetBrains lit déjà `CLAUDE.md` : voir [Instructions](1-instructions.md) |
| Indisponible | Suivez le guide en entier |

Suite : [Instructions](1-instructions.md)
