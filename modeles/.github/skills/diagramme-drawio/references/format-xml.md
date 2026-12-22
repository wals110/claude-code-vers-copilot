# Écrire ou modifier le XML draw.io à la main

À utiliser pour retoucher un fichier existant, ou quand Python n'est pas disponible.

## Structure minimale

```xml
<mxfile>
  <diagram id="page-1" name="Page-1">
    <mxGraphModel grid="1" gridSize="10" page="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <mxCell id="api" value="API" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#EDE4FA;strokeColor=#7E57C2;" vertex="1" parent="1">
          <mxGeometry x="40" y="40" width="140" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="db" value="Base" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=9;fillColor=#E1E6FB;strokeColor=#5468C4;" vertex="1" parent="1">
          <mxGeometry x="280" y="35" width="120" height="70" as="geometry"/>
        </mxCell>
        <mxCell id="lien1" value="lit" style="edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;" edge="1" parent="1" source="api" target="db">
          <mxGeometry relative="1" as="geometry"/>
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

## Règles

- Les cellules `0` et `1` sont obligatoires. Chaque `id` est unique.
- Une forme porte `vertex="1"`, un lien porte `edge="1"`, jamais les deux.
- Un lien pointe vers des `id` existants avec `source` et `target`, et contient toujours un `mxGeometry`.
- Dans un groupe (`container=1`), les enfants ont `parent="id-du-groupe"` et des coordonnées **relatives au groupe**.
- Échappe `&`, `<`, `>` et `"` dans les attributs : `&amp;`, `&lt;`, `&gt;`, `&quot;`. Un retour à la ligne s'écrit `&lt;br&gt;`.
- N'écris jamais de contenu compressé.
- Aligne les positions sur 10 et laisse au moins 60 pixels entre deux formes.

## Formes utiles

| Forme | Début du style |
|---|---|
| Rectangle arrondi | `rounded=1;whiteSpace=wrap;html=1;` |
| Pilule | `rounded=1;arcSize=50;whiteSpace=wrap;html=1;` |
| Losange | `rhombus;whiteSpace=wrap;html=1;` |
| Cylindre | `shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=9;` |
| Document | `shape=document;whiteSpace=wrap;html=1;boundedLbl=1;` |
| Hexagone | `shape=hexagon;perimeter=hexagonPerimeter2;whiteSpace=wrap;html=1;fixedSize=1;size=14;` |
| Groupe | `rounded=1;container=1;collapsible=0;dashed=1;html=1;verticalAlign=top;align=left;` |

## Cas du `.drawio.svg`

Le diagramme y est stocké deux fois : l'image, et le XML dans l'attribut `content`. Ne modifie pas ce fichier à la main, les deux versions divergeraient. Modifie le `.drawio`, puis demande à l'utilisateur de réexporter le SVG depuis draw.io, avec l'option qui inclut une copie du diagramme.

Référence officielle : https://www.drawio.com/docs/reference/file-format/
