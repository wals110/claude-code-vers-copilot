# 6. Sources et points incertains

Pages consultées le 22 décembre 2026. Certaines ont été lues dans une copie datant d'octobre à décembre 2026.

## GitHub

- [Types d'instructions pris en charge](https://docs.github.com/en/copilot/reference/custom-instructions-support)
- [Fiche de référence des personnalisations](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
- [Configuration des hooks](https://docs.github.com/en/copilot/reference/hooks-configuration)
- [Changelog JetBrains, 11 mars 2026](https://github.blog/changelog/2026-03-11-major-agentic-capabilities-improvements-in-github-copilot-for-jetbrains-ides/)
- [Changelog JetBrains, 2 juin 2026](https://github.blog/changelog/2026-06-02-introducing-copilot-cli-and-agentic-capabilities-enhancements-in-jetbrains-ides/)

## VS Code

- [Référence des instructions](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference)
- [Référence des skills](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
- [Référence des agents](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference)
- [Hooks](https://code.visualstudio.com/docs/agent-customization/hooks)
- [Migration vers le harnais Copilot](https://code.visualstudio.com/docs/agent-customization/migrate-customizations)

## Comparatif tiers

- [AI Harness Engineering Compatibility Matrix](https://codylindley.github.io/ai-harness-engineering-compatibility-matrix/) (novembre 2026)

## Points incertains

| Sujet | Pourquoi | Que faire |
|---|---|---|
| Hooks dans JetBrains | Le changelog et la fiche de référence se contredisent | Tester le blocage |
| `AGENTS.md` et `CLAUDE.md` dans JetBrains | Annoncés, mais absents du tableau de référence | Préférer `.github/copilot-instructions.md` |
| Imports `@` dans les IDE | Documentés pour le CLI seulement | Ne pas s'y fier |
| Règle « Editor preview features » pour les hooks | Exigée en mars 2026, statut actuel non confirmé | Demander à l'administrateur |
| Variables et syntaxes de skill propres à Claude Code | Absentes de la référence VS Code | Remplacer ou tester |

Une erreur ou un changement ? Ouvrez une issue avec le lien vers la source et la version de votre IDE.
