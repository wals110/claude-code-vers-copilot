# Instructions du projet

<!-- Modèle : remplacez les passages entre crochets, supprimez le reste. -->

## Contexte

[Une ou deux phrases : à quoi sert le projet, pour qui.]

- Langage : Python [version]
- Bibliothèques principales : [pandas, scikit-learn…]
- Tests : `[commande]`
- Lint et formatage : `[commande]`

## Organisation du code

- `src/` : code réutilisable
- `notebooks/` : exploration uniquement
- `tests/` : tests automatiques

## Méthode de travail

1. Lis le code concerné avant de proposer une modification.
2. Pour un changement qui touche plusieurs fichiers, présente un plan court et attends la validation.
3. Fais la plus petite modification qui répond au besoin.
4. Ajoute ou adapte les tests, puis lance-les.
5. Termine par un résumé : ce qui change, ce qui a été testé, ce qui reste incertain.

## Règles

- Réponds en français. [Langue du code et des commentaires.]
- N'invente ni fonction, ni colonne, ni résultat. Dis ce que tu n'as pas pu vérifier.
- N'ajoute pas de dépendance sans demander.
- N'écris jamais de secret ni de donnée réelle dans le code, les tests ou les notebooks.
- Ne fais ni commit ni push sans demande explicite.

## Data science

- Sépare entraînement, validation et test avant tout prétraitement ajusté sur les données.
- Fixe les graines aléatoires et note les paramètres.
- Compare toujours à une référence simple.
- Donne la métrique avec la taille de l'échantillon et ses limites.
