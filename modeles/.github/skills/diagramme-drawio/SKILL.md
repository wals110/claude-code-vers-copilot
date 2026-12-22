---
name: diagramme-drawio
description: Crée, modifie ou relit un diagramme draw.io (.drawio ou .drawio.svg) - architecture, flux de données, processus, organigramme de décision, séquence d'appels. À utiliser quand l'utilisateur demande un schéma, un diagramme, de visualiser une architecture ou un flux, ou cite draw.io ou diagrams.net.
argument-hint: "[sujet, dossier de code ou fichier .drawio]"
---

# Diagramme draw.io

Tu décris le diagramme dans une petite spec JSON. Le script [drawio.py](./scripts/drawio.py) calcule les positions et écrit un fichier modifiable dans draw.io. N'écris pas les coordonnées à la main.

Le script n'utilise que Python 3.9 ou plus récent, sans installation ni accès réseau. Lance-le avec `python`, ou `py` / `python3` selon le poste. Dans les commandes ci-dessous, remplace `<skill>` par le dossier de ce fichier.

## Créer un diagramme

1. **Comprendre.** Lis le code ou le texte concerné. Relève les éléments et les relations réels. N'invente aucun composant : signale ce que tu supposes.
2. **Choisir la vue.** Un diagramme répond à une seule question.

   | Question | Réglage |
   |---|---|
   | Quels composants, et qui parle à qui ? | `"type": "flux"`, `"direction": "LR"`, avec des groupes |
   | Quelles étapes, quelles décisions ? | `"type": "flux"`, `"direction": "TB"` |
   | Dans quel ordre se font les appels ? | `"type": "sequence"` |

3. **Limiter.** Vise 4 à 10 éléments. Au-delà de 14, propose deux diagrammes.
4. **Écrire la spec** à côté du futur diagramme, par exemple `docs/diagrammes/paiement.spec.json`. Le format complet est dans [spec.md](./references/spec.md). Pars de l'exemple le plus proche :
   [architecture](./exemples/architecture.json), [processus](./exemples/processus.json) ou [séquence](./exemples/sequence.json).
5. **Construire** les deux formats :

   ```bash
   python <skill>/scripts/drawio.py construire docs/diagrammes/paiement.spec.json docs/diagrammes/paiement.drawio docs/diagrammes/paiement.drawio.svg
   ```

   `.drawio` se modifie dans draw.io. `.drawio.svg` s'affiche dans un README et reste modifiable dans draw.io.
6. **Contrôler.** Corrige la spec si le script affiche une erreur ou `ATTENTION`. Relis ensuite chaque lien : sens de la flèche, verbe, élément oublié.
7. **Rendre compte** : fichiers créés, suppositions faites, points à vérifier. Demande à l'utilisateur d'ouvrir le diagramme : tu n'as pas vu le rendu.

## Modifier un diagramme existant

1. Lis-le d'abord : `python <skill>/scripts/drawio.py lire fichier.drawio`
2. **Une spec existe et l'utilisateur n'a rien retouché dans draw.io** : modifie la spec, puis reconstruis avec `--remplacer`.
3. **Sinon, ou en cas de doute** : ne reconstruis pas, la mise en page manuelle serait perdue. Modifie directement le XML du `.drawio` en suivant [format-xml.md](./references/format-xml.md), en touchant le moins de cellules possible.
4. Vérifie : `python <skill>/scripts/drawio.py verifier fichier.drawio`

N'utilise `--remplacer` qu'après l'accord de l'utilisateur.

## Sans Python

Si aucun Python n'est disponible, dis-le, puis écris un `.drawio` non compressé en suivant [format-xml.md](./references/format-xml.md). Préviens que la disposition sera à ajuster dans draw.io.

## Règles

- Écris les textes dans la langue de l'utilisateur, avec les noms utilisés dans le code.
- Étiquette les liens avec un verbe ou un protocole court : « publie », « lit », « HTTPS ».
- Donne le même `type` aux éléments de même nature : la couleur porte un sens.
- Trait plein pour l'appel, `"pointille": true` pour une réponse ou un traitement différé.
- N'écris ni secret, ni identifiant, ni donnée personnelle, ni adresse interne dans un diagramme.
- N'envoie jamais un diagramme vers un service en ligne.
