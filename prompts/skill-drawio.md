# Installer le skill draw.io dans Copilot

Le skill [`diagramme-drawio`](../modeles/.github/skills/diagramme-drawio/SKILL.md) permet de demander à Copilot un schéma modifiable dans draw.io. Il fonctionne sans installation ni accès réseau : il faut seulement Python 3.9 ou plus récent sur le poste.

![Exemple d'architecture](../modeles/.github/skills/diagramme-drawio/exemples/architecture.drawio.svg)

## 1. Copier le skill dans votre projet

Téléchargez ce dépôt (**Code > Download ZIP**), décompressez-le, puis, depuis la racine de votre projet :

```powershell
# Windows
New-Item -ItemType Directory -Force ".github\skills" | Out-Null
Copy-Item "C:\chemin\claude-code-vers-copilot-main\modeles\.github\skills\diagramme-drawio" ".github\skills\" -Recurse
```

```bash
# macOS / Linux
mkdir -p .github/skills
cp -R /chemin/claude-code-vers-copilot-main/modeles/.github/skills/diagramme-drawio .github/skills/
```

Pour l'avoir dans tous vos projets, copiez-le plutôt dans `~/.copilot/skills/`. Ne gardez pas les deux copies.

## 2. Donner ce prompt à Copilot

Nouvelle session, mode **Agent**, sur une branche :

```text
Je viens de copier un skill dans .github/skills/diagramme-drawio.
Vérifie qu'il fonctionne ici avant que je l'utilise.

ÉTAPE 1 - CONTRÔLE, SANS RIEN MODIFIER
- Lis SKILL.md, references/spec.md et scripts/drawio.py.
- Dis-moi si tu détectes le skill « diagramme-drawio » dans cette
  session, et s'il existe un autre skill draw.io qui ferait doublon,
  y compris dans .claude/skills.
- Confirme que le script n'accède pas au réseau et n'écrit que les
  fichiers de sortie demandés.
- Trouve la commande Python disponible : python, py ou python3.
  N'installe rien.
Présente le résultat, puis attends ma validation.

ÉTAPE 2 - ESSAI, APRÈS MA VALIDATION
- Construis l'exemple exemples/architecture.json vers
  docs/diagrammes/essai.drawio et docs/diagrammes/essai.drawio.svg.
- Lance la commande « verifier » sur les deux fichiers.
- Montre-moi les commandes exactes et leurs sorties.

ÉTAPE 3 - ADAPTATION, SEULEMENT SI NÉCESSAIRE
- Si la commande Python est différente, propose la correction de
  SKILL.md et montre le diff avant de l'écrire.
- Ne change ni le champ name ni le nom du dossier.
- Ne modifie pas le script sans m'expliquer l'erreur constatée.

RÈGLES
- Ni commit ni push. N'ouvre aucun fichier .env, secret ou notebook.
- Si quelque chose échoue, donne l'erreur exacte au lieu de
  supposer que cela fonctionne.
```

## 3. Vérifier vous-même

1. Tapez `/` dans le chat : `diagramme-drawio` doit apparaître.
2. Ouvrez `essai.drawio` dans draw.io et déplacez un bloc : les flèches doivent suivre.
3. Essayez une demande réelle :

   > Fais un diagramme d'architecture draw.io du module `src/…`. Montre seulement les composants principaux et indique ce que tu supposes.

4. Relisez chaque flèche. Un diagramme généré peut être joli et faux.
5. Supprimez les fichiers `essai`.

## Ouvrir les diagrammes

| Outil | Comment |
|---|---|
| JetBrains | Plugin draw.io / diagrams.net, qui [fonctionne hors ligne](https://www.drawio.com/docs/integrations/third-party/) |
| VS Code | Extension Draw.io Integration, [hors ligne par défaut](https://github.com/hediet/vscode-drawio) |
| Application | draw.io Desktop |
| README, Markdown | Insérez le `.drawio.svg` comme une image |

Installez uniquement les plugins autorisés par votre entreprise. N'ouvrez pas un diagramme interne sur un site en ligne sans accord.

## Vous avez déjà un skill de diagrammes pour Claude Code ?

Ajoutez ceci à la fin de l'étape 1 :

```text
Compare-le aussi avec mon skill existant .claude/skills/<nom>.
Liste ce que mon skill fait en plus, ce qui dépend de Claude Code
(noms d'outils, $ARGUMENTS, variables CLAUDE_*, chemins personnels),
et propose lequel garder. Ne fusionne rien sans mon accord.
```

## En cas de problème

| Symptôme | Solution |
|---|---|
| Le skill n'apparaît pas | Le dossier doit s'appeler exactement `diagramme-drawio`, et contenir `SKILL.md` directement. Ouvrez une nouvelle session |
| `python` introuvable | Essayez `py`. Sans Python, Copilot écrit le XML lui-même, avec une disposition moins soignée |
| « existe déjà » | Protection contre la perte de vos retouches. Choisissez un autre nom ou acceptez `--remplacer` |
| Copilot écrit le XML à la main | Demandez : « utilise le script du skill diagramme-drawio » |
| Diagramme trop chargé | Demandez deux vues, ou 8 éléments au plus |

## Autres solutions

L'éditeur de draw.io publie aussi son propre [serveur MCP et un skill](https://github.com/jgraph/drawio-mcp). Vérifiez avec votre entreprise avant d'utiliser une version hébergée : le contenu des diagrammes peut alors sortir de votre poste.
