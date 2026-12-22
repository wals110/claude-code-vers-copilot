# 4. Réglages JetBrains et VS Code

## À demander à l'administrateur Copilot

- La règle **Editor preview features** est-elle active ?
- Quels modèles sont autorisés ?
- Les serveurs MCP sont-ils autorisés, et lesquels ?
- Les hooks sont-ils autorisés ou restreints ?
- L'agent Claude est-il autorisé ? Voir [Avant de migrer](0-agent-claude.md).

Si une fonction est désactivée par l'organisation, elle ne se contourne pas : adaptez la migration, ou demandez son activation.

## JetBrains (PyCharm, IntelliJ, DataGrip…)

1. Mettez à jour le plugin **GitHub Copilot**.
2. Ouvrez Copilot Chat et passez en mode **Agent**.
3. Ouvrez la roue dentée du panneau de chat, puis **Customizations** : vous y retrouvez les instructions, les skills, les agents et les prompts détectés.
4. Dans **Settings > Tools > GitHub Copilot > Customizations**, vérifiez que « Use AGENTS.md file » et « Use CLAUDE.md file » sont cochés. `/memory` dans le chat ouvre aussi ces réglages.
5. Une rubrique grisée avec un ⚠️ ? Survolez l'icône pour lire la raison : il peut s'agir d'une restriction de l'organisation.
6. Ouvrez une nouvelle session après chaque changement.

La fiche de référence GitHub classe encore la plupart des personnalisations JetBrains en préversion. Seuls les serveurs MCP y sont indiqués comme pleinement pris en charge.

## VS Code

VS Code fait tourner plusieurs harnais. Pour suivre ce guide, **choisissez Copilot**, pas Local : Local est déprécié et sera supprimé en février 2027.

1. Mettez à jour VS Code et Copilot.
2. Choisissez **Copilot** comme cible de session.
3. Lancez **Chat: Open Customizations** depuis la palette de commandes.
4. Vérifiez que les instructions, les skills et les agents apparaissent.

À savoir :

- Les réglages `chat.useClaudeMdFile`, `chat.useClaudeHooks` et `chat.hookFilesLocations`, cités dans beaucoup de tutoriels, concernent le harnais Local. Ils ne pilotent pas le harnais Copilot.
- L'onglet **Migrations** du même écran sert à passer de Local à Copilot. Il ne convertit pas une configuration Claude Code complète.
- Le harnais Claude de VS Code lit nativement `CLAUDE.md`, mais il est désactivé quand des réglages Copilot gérés par l'entreprise s'appliquent, sauf autorisation de l'administrateur : voir [Avant de migrer](0-agent-claude.md).

## Serveurs MCP

| IDE | Emplacement |
|---|---|
| VS Code (harnais Copilot) | `.mcp.json` à la racine, ou `~/.copilot/mcp-config.json` |
| JetBrains | `mcp.json` du plugin, ouvert depuis les réglages MCP de Copilot |

N'écrivez jamais un jeton dans ces fichiers. Utilisez des variables d'environnement.

## Notebooks et data science

- Demandez de petites modifications, cellule par cellule, et relisez le diff.
- Mettez la logique réutilisable dans des modules `.py` testés, et gardez le notebook pour l'exploration.
- Videz les sorties avant de valider : elles peuvent contenir des données réelles.
- Ne collez pas de données de production dans le chat. Donnez plutôt le schéma et quelques lignes fictives.

Un exemple de règle ciblée se trouve dans [`notebooks.instructions.md`](../modeles/.github/instructions/notebooks.instructions.md).

Suite : [Checklist de validation](5-checklist.md)
