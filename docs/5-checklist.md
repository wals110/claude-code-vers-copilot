# 5. Checklist de validation

À dérouler **dans chaque IDE**, dans une nouvelle session.

## Préparation

- [ ] Disponibilité de l'agent Claude vérifiée dans chaque IDE
- [ ] Branche de migration créée, `.claude/` conservé
- [ ] Inventaire généré avec `outils/inventaire.py`
- [ ] Tâche de référence choisie : petite, représentative, avec un résultat attendu
- [ ] Règles de l'organisation connues (préversions, MCP, hooks)

## Instructions

- [ ] JetBrains seul : `CLAUDE.md` conservé tel quel
- [ ] Avec VS Code : `AGENTS.md` créé, court et sans secret ; `CLAUDE.md` réduit à `@AGENTS.md`
- [ ] Cases AGENTS.md et CLAUDE.md vérifiées dans JetBrains
- [ ] Règles chargées une seule fois
- [ ] Imports `@` remplacés
- [ ] Noms d'outils et commandes propres à Claude Code retirés
- [ ] Phrase témoin visible dans JetBrains
- [ ] Phrase témoin visible dans VS Code, si vous l'utilisez
- [ ] Phrase témoin retirée

## Skills et agents

- [ ] Chaque `name` est identique au nom de son dossier
- [ ] Les skills apparaissent dans l'écran Customizations
- [ ] Un skill automatique se déclenche sur une demande naturelle
- [ ] Un skill manuel se lance avec `/`
- [ ] Un agent en lecture seule ne peut pas modifier un fichier
- [ ] Aucun skill en double

## Hooks

- [ ] Le script bloque en ligne de commande (code 2)
- [ ] Le script laisse passer une commande normale (code 0)
- [ ] Le blocage est constaté dans VS Code
- [ ] Le blocage est constaté dans JetBrains, **ou** un contrôle de remplacement est en place
- [ ] Le hook s'exécute une seule fois
- [ ] Les contrôles critiques existent aussi en pre-commit, en CI ou côté serveur

## Bilan

- [ ] Tâche de référence rejouée sans redonner les consignes
- [ ] Résultat comparé à celui obtenu avec Claude Code
- [ ] Écarts notés et instructions ajustées
- [ ] Changements relus et validés avec l'équipe
- [ ] Anciens fichiers retirés seulement après validation

## Dépannage

| Symptôme | À vérifier |
|---|---|
| Instructions ignorées | Nom exact du fichier, présence à la racine ouverte dans l'IDE, cases cochées dans JetBrains, nouvelle session |
| Skill invisible | `name` différent du dossier, majuscules ou espaces, mauvais emplacement |
| Skill jamais déclenché | `description` trop vague, `disable-model-invocation: true` |
| Tous les outils sont bloqués | Le hook plante : testez la commande dans un terminal |
| Hook sans effet | Préversion désactivée, IDE non compatible, délai dépassé |
| Hook exécuté deux fois | Même contrôle dans `.claude/settings.json` et `.github/hooks/` |
| Réponses contradictoires | Plusieurs fichiers d'instructions qui divergent |

Suite : [Sources et points incertains](6-sources.md)
