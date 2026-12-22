---
name: revue
description: Relit les modifications en cours et signale les bugs, les risques et les tests manquants. À lancer à la main avant une pull request.
argument-hint: "[fichier ou dossier]"
disable-model-invocation: true
---

# Revue avant pull request

Relis la cible donnée par l'utilisateur. Sans cible, relis les modifications non validées. Ne modifie aucun fichier.

1. Résume l'intention du changement en une phrase.
2. Lis aussi le code appelant et les tests existants.
3. Cherche, dans cet ordre : erreurs de logique, cas limites, fuites de données, secrets, tests manquants.
4. En data science, vérifie aussi la séparation des jeux de données et la reproductibilité.

## Résultat attendu

Un tableau : gravité, fichier et ligne, problème, correction proposée. Classe du plus grave au moins grave. Si tu ne trouves rien, dis-le et précise ce que tu n'as pas pu vérifier.
