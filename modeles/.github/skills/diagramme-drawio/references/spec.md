# Format de la spec JSON

```json
{
  "titre": "Titre affiché en haut",
  "type": "flux",
  "direction": "LR",
  "theme": "mauve",
  "groupes": [{ "id": "app", "label": "Application" }],
  "noeuds": [
    { "id": "api", "label": "API", "detail": "précision courte", "type": "service", "groupe": "app" },
    { "id": "db", "label": "Base clients", "type": "donnees" }
  ],
  "liens": [{ "de": "api", "vers": "db", "label": "lit", "pointille": false }]
}
```

## Racine

| Champ | Valeurs | Défaut |
|---|---|---|
| `titre` | Texte | Aucun |
| `type` | `flux`, `sequence` | `flux` |
| `direction` | `LR` (gauche à droite), `TB` (haut en bas), pour `flux` seulement | `LR` |
| `theme` | `mauve`, `sobre` | `mauve` |
| `groupes` | Liste `{id, label}`, pour `flux` seulement | Vide |
| `noeuds` | Liste, obligatoire | |
| `liens` | Liste | Vide |

## Nœuds

| Champ | Rôle |
|---|---|
| `id` | Obligatoire, unique, sans espace |
| `label` | Obligatoire, 1 à 4 mots |
| `detail` | Précision en petit, 6 mots au plus |
| `type` | Forme et couleur, voir plus bas. Défaut : `service` |
| `groupe` | `id` d'un groupe |
| `colonne` | Force la position dans le sens de lecture (0, 1, 2…). À utiliser seulement si le résultat automatique est mauvais |

| `type` | Pour | Forme |
|---|---|---|
| `service` | Application, API, traitement | Rectangle |
| `utilisateur` | Personne, point de départ | Pilule |
| `donnees` | Base, cache, file, stockage | Cylindre |
| `ia` | Modèle, agent | Hexagone |
| `decision` | Question, condition | Losange |
| `document` | Fichier, rapport | Document |
| `externe` | Système tiers | Rectangle gris |
| `resultat` | Fin, livrable | Pilule verte |
| `alerte` | Erreur, blocage | Rectangle rouge |

## Liens

| Champ | Rôle |
|---|---|
| `de`, `vers` | `id` des nœuds, obligatoires |
| `label` | 1 à 4 mots |
| `pointille` | `true` pour une réponse ou un traitement différé |

- En `flux`, l'ordre des nœuds dans la liste aide la mise en page : mets-les dans l'ordre de lecture. Les boucles sont acceptées, mais pas un lien d'un nœud vers lui-même.
- En `sequence`, les nœuds sont les participants, de gauche à droite, et les liens sont les messages, de haut en bas. Un participant peut s'envoyer un message à lui-même.

## Si le résultat ne convient pas

| Problème | Correction |
|---|---|
| Trop large | Passer `direction` à `TB`, raccourcir les labels |
| Trop de croisements | Retirer les liens secondaires, changer l'ordre des nœuds ou scinder |
| Un nœud est mal placé | Ajouter `colonne` |
| Texte trop long | Déplacer une partie dans `detail` |
