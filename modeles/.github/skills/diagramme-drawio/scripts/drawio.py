#!/usr/bin/env python3
"""Construit, vérifie et lit des diagrammes draw.io. Python standard, sans réseau.

  python drawio.py construire spec.json sortie.drawio [autre.drawio.svg] [--remplacer]
  python drawio.py verifier  fichier.drawio
  python drawio.py lire      fichier.drawio

Le format de la spec est décrit dans references/spec.md.
"""

import argparse
import base64
import html
import json
import math
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

# type -> (forme, couleur)
TYPES = {
    "service": ("rect", "principal"),
    "utilisateur": ("pilule", "humain"),
    "donnees": ("cylindre", "donnees"),
    "ia": ("hexagone", "ia"),
    "decision": ("losange", "decision"),
    "document": ("document", "neutre"),
    "externe": ("rect", "neutre"),
    "resultat": ("pilule", "resultat"),
    "alerte": ("rect", "alerte"),
}

# couleur -> (fond, contour)
THEMES = {
    "mauve": {
        "principal": ("#EDE4FA", "#7E57C2"), "humain": ("#FBE4F1", "#C2569B"),
        "donnees": ("#E1E6FB", "#5468C4"), "ia": ("#DCC8F7", "#5E35B1"),
        "decision": ("#FFF1D6", "#C98A1B"), "resultat": ("#DFF3E6", "#3F9464"),
        "neutre": ("#F4F2F7", "#8B8499"), "alerte": ("#FCE1E1", "#C74646"),
        "groupe": ("#FAF7FE", "#B9A3DC"), "texte": "#2E2440", "trait": "#6B5B8A",
    },
    "sobre": {
        "principal": ("#E3EDF9", "#3F72AF"), "humain": ("#F6E9DC", "#B07335"),
        "donnees": ("#DFF0F0", "#2F8585"), "ia": ("#E8E3F5", "#6A56A8"),
        "decision": ("#FFF4D9", "#BD8A1D"), "resultat": ("#E1F2E5", "#3F8F5B"),
        "neutre": ("#F3F4F6", "#7C8594"), "alerte": ("#FBE3E3", "#C24444"),
        "groupe": ("#FAFBFC", "#AEB8C6"), "texte": "#1F2937", "trait": "#566275",
    },
}

STYLES = {
    "rect": "rounded=1;arcSize=12;",
    "pilule": "rounded=1;arcSize=50;",
    "cylindre": "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=9;",
    "hexagone": "shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size=14;",
    "losange": "rhombus;",
    "document": "shape=document;boundedLbl=1;size=0.16;",
}

POLICE = "Helvetica"
MARGE = 40
PAS_PORT = 24      # écart minimal entre deux flèches sur un même côté
PAS_PISTE = 14     # écart entre deux segments parallèles
ENTETE = 34        # hauteur du titre d'un groupe


class ErreurSpec(Exception):
    pass


# ---------------------------------------------------------------- texte

def largeur(texte, taille=13, gras=False):
    """Largeur approchée en pixels, légèrement surestimée."""
    total = 0.0
    for c in texte:
        if c in "iljtfrI.,:;'|!()[] ":
            total += 0.34
        elif c in "mwMW@%":
            total += 0.92
        elif c.isupper():
            total += 0.72
        else:
            total += 0.57
    return total * taille * (1.07 if gras else 1.0)


def couper(texte, maxi, taille=13, gras=False):
    lignes = []
    for partie in str(texte).split("\n"):
        courante = ""
        # espace insécable avant ? ! : ; pour ne pas les isoler en fin de texte
        for mot in re.sub(r" +([?!:;»])", "\u00a0\\1", partie).split(" "):
            essai = f"{courante} {mot}".strip()
            if courante and largeur(essai, taille, gras) > maxi:
                lignes.append(courante)
                courante = mot
            else:
                courante = essai
        lignes.append(courante)
    return lignes or [""]


# ---------------------------------------------------------------- spec

def verifier_spec(spec):
    if not isinstance(spec, dict):
        raise ErreurSpec("la spec doit être un objet JSON")
    if spec.get("theme", "mauve") not in THEMES:
        raise ErreurSpec(f"theme inconnu : choisir parmi {', '.join(THEMES)}")
    if spec.get("type", "flux") not in ("flux", "sequence"):
        raise ErreurSpec("type inconnu : flux ou sequence")
    if spec.get("direction", "LR") not in ("LR", "TB"):
        raise ErreurSpec("direction inconnue : LR (gauche à droite) ou TB (haut en bas)")
    noeuds = spec.get("noeuds")
    if not isinstance(noeuds, list) or not noeuds:
        raise ErreurSpec("« noeuds » doit être une liste non vide")
    ids = set()
    groupes = {g.get("id") for g in spec.get("groupes", [])}
    for n in noeuds:
        if not n.get("id") or not n.get("label"):
            raise ErreurSpec(f"chaque nœud a besoin de id et label : {n}")
        if n["id"] in ids or n["id"] in groupes:
            raise ErreurSpec(f"id en double : {n['id']}")
        ids.add(n["id"])
        if n.get("type", "service") not in TYPES:
            raise ErreurSpec(f"type de nœud inconnu : {n['type']} (choisir parmi {', '.join(TYPES)})")
        if n.get("groupe") is not None and n["groupe"] not in groupes:
            raise ErreurSpec(f"groupe inconnu : {n['groupe']}")
        colonne = n.get("colonne")
        if colonne is not None and (type(colonne) is not int or colonne < 0):
            raise ErreurSpec(f"colonne doit être un entier positif ou nul : {n['id']}")
    for lien in spec.get("liens", []):
        for bout in ("de", "vers"):
            if lien.get(bout) not in ids:
                raise ErreurSpec(f"lien vers un nœud inconnu : {lien}")
        if lien["de"] == lien["vers"] and spec.get("type", "flux") == "flux":
            raise ErreurSpec(f"un nœud ne peut pas pointer sur lui-même : {lien}")


# ---------------------------------------------------------------- disposition « flux »

def calculer_rangs(noeuds, liens):
    """Plus long chemin, après retrait des liens qui ferment une boucle."""
    suivants = {n["id"]: [] for n in noeuds}
    for lien in liens:
        suivants[lien["de"]].append(lien["vers"])
    etat, ordre, retours = {}, [], set()

    def visiter(depart):
        pile = [(depart, iter(suivants[depart]))]
        etat[depart] = 1
        while pile:
            courant, reste = pile[-1]
            for v in reste:
                if etat.get(v) == 1:
                    retours.add((courant, v))
                elif v not in etat:
                    etat[v] = 1
                    pile.append((v, iter(suivants[v])))
                    break
            else:
                etat[courant] = 2
                ordre.append(courant)
                pile.pop()

    for n in noeuds:
        if n["id"] not in etat:
            visiter(n["id"])
    rang = {n["id"]: 0 for n in noeuds}
    for u in reversed(ordre):
        for v in suivants[u]:
            if (u, v) not in retours:
                rang[v] = max(rang[v], rang[u] + 1)
    # un point de départ secondaire se rapproche de ce qu'il alimente
    arrivees = {v for u in suivants for v in suivants[u]}
    for u in suivants:
        if u not in arrivees and suivants[u]:
            rang[u] = min(rang[v] for v in suivants[u]) - 1
    for n in noeuds:
        if n.get("colonne") is not None:
            rang[n["id"]] = n["colonne"]
    utiles = {r: i for i, r in enumerate(sorted(set(rang.values())))}
    return {k: utiles[r] for k, r in rang.items()}


def point_bord(forme, frac):
    """Position (0..1) du bord d'entrée d'une forme, à la hauteur frac."""
    ecart = abs(frac - 0.5)
    return ecart if forme == "losange" else 0.0


def disposer_flux(spec):
    """Place les nœuds et trace les liens dans un repère (a, b).

    a = axe de lecture, b = axe perpendiculaire. LR : a = x. TB : a = y.
    """
    horizontal = spec.get("direction", "LR") == "LR"
    liens = [dict(lien) for lien in spec.get("liens", [])]
    noeuds = [dict(n) for n in spec["noeuds"]]
    par_id = {n["id"]: n for n in noeuds}
    rang = calculer_rangs(noeuds, liens)
    nb_rangs = max(rang.values()) + 1

    sortants = {k: [] for k in par_id}
    entrants = {k: [] for k in par_id}
    for i, lien in enumerate(liens):
        sortants[lien["de"]].append(i)
        entrants[lien["vers"]].append(i)
        lien["lignes"] = couper(lien["label"], 130, 11) if lien.get("label") else []
        lien["la"] = max((largeur(t, 11) for t in lien["lignes"]), default=0) + (8 if lien["lignes"] else 0)
        lien["ha"] = 14 * len(lien["lignes"])

    # taille des nœuds
    for n in noeuds:
        forme, _ = TYPES[n.get("type", "service")]
        n["forme"] = forme
        utile = 116 if forme == "losange" else 150
        n["titre"] = couper(n["label"], utile, 13, True)
        n["glose"] = couper(n["detail"], utile, 11) if n.get("detail") else []
        l_texte = max([largeur(t, 13, True) for t in n["titre"]] + [largeur(t, 11) for t in n["glose"]])
        h_texte = 17 * len(n["titre"]) + 15 * len(n["glose"])
        ports = max(len(sortants[n["id"]]), len(entrants[n["id"]]), 1)
        l, h = max(120, l_texte + 32), max(56, h_texte + 26)
        if forme == "losange":
            l, h = max(130, l_texte * 1.75), max(84, h_texte * 2.3)
        elif forme == "cylindre":
            h += 14
        elif forme == "document":
            h += 10
        elif forme == "hexagone":
            l += 18
        if horizontal:
            h = max(h, ports * PAS_PORT + 12)
        else:
            l = max(l, ports * PAS_PORT + 12)
        n["l"], n["h"] = math.ceil(l / 10) * 10, math.ceil(h / 10) * 10
        n["da"], n["db"] = (n["l"], n["h"]) if horizontal else (n["h"], n["l"])

    # une bande par groupe ; les nœuds sans groupe partagent une bande « None »
    bandes = []
    for n in noeuds:
        if n.get("groupe") not in bandes:
            bandes.append(n.get("groupe"))
    cases = {(g, r): [] for g in bandes for r in range(nb_rangs)}
    for n in noeuds:
        cases[n.get("groupe"), rang[n["id"]]].append(n["id"])

    # ordre dans chaque case : moyenne des voisins, quelques passes
    voisins = {k: [liens[i]["de"] for i in entrants[k]] + [liens[i]["vers"] for i in sortants[k]] for k in par_id}

    def positions():
        pos = {}
        for r in range(nb_rangs):
            for ig, g in enumerate(bandes):
                case = cases[g, r]
                for i, k in enumerate(case):
                    pos[k] = ig * 100 + i - (len(case) - 1) / 2
        return pos

    for _ in range(6):
        pos = positions()
        for case in cases.values():
            case.sort(key=lambda k: (sum(pos[v] for v in voisins[k]) / len(voisins[k])) if voisins[k] else pos[k])

    # position b : bandes empilées, cases centrées dans leur bande
    ecart_b = 44
    b = 0
    cadres = {}
    for g in bandes:
        haut = b + (0 if g is None else (ENTETE + 6 if horizontal else 18))
        tailles = [sum(par_id[k]["db"] for k in cases[g, r]) + ecart_b * max(0, len(cases[g, r]) - 1)
                   for r in range(nb_rangs)]
        etendue = max(tailles)
        if g is not None and not horizontal:
            titre = next(x["label"] for x in spec["groupes"] if x["id"] == g)
            etendue = max(etendue, largeur(titre, 12, True) + 10)
        for r in range(nb_rangs):
            curseur = haut + (etendue - tailles[r]) / 2
            for k in cases[g, r]:
                par_id[k]["b"] = curseur
                curseur += par_id[k]["db"] + ecart_b
        bas = haut + etendue + (0 if g is None else 18)
        if g is not None:
            cadres[g] = [b, bas]
        b = bas + 60

    centre = {k: n["b"] + n["db"] / 2 for k, n in par_id.items()}

    # couloirs : b libre à traverser pour les liens qui sautent des colonnes
    def obstacles(r1, r2):
        res = [(n["b"] - 12, n["b"] + n["db"] + 12) for k, n in par_id.items() if r1 <= rang[k] <= r2]
        for g, (haut, bas) in cadres.items():
            if horizontal:
                res += [(haut - 6, haut + ENTETE), (bas - 6, bas + 6)]
            else:
                res += [(haut - 6, haut + 6), (bas - 6, bas + 6)]
        return res

    # deux passes : les ports dépendent des couloirs, et inversement
    for _ in range(2):
        # ports : triés selon la position de l'autre bout
        for k, n in par_id.items():
            for cle, indices, autre in (("bs", sortants[k], "vers"), ("bt", entrants[k], "de")):
                indices.sort(key=lambda i: centre[liens[i][autre]] if liens[i].get("couloir") is None else liens[i]["couloir"])
                for j, i in enumerate(indices):
                    pas = n["db"] / (len(indices) + 1) if n["forme"] == "losange" else PAS_PORT
                    liens[i][cle] = centre[k] + (j - (len(indices) - 1) / 2) * pas

        couloirs = []
        for lien in liens:
            rs, rt = rang[lien["de"]], rang[lien["vers"]]
            lien["rs"], lien["rt"] = rs, rt
            lien["couloir"] = None
            if rt == rs + 1:
                continue
            r1, r2 = min(rs + 1, rt), max(rs, rt - 1)
            demi = (max(lien["ha"], 0) if horizontal else lien["la"]) / 2 + 5
            gene = [(x - demi, y + demi) for x, y in obstacles(r1, r2)]
            gene += [(x - demi, y + demi) for x, y, c1, c2 in couloirs if c1 <= r2 and r1 <= c2]
            cible = (lien["bs"] + lien["bt"]) / 2
            candidats = [lien["bs"], lien["bt"]] + [v for x, y in gene for v in (x - 1, y + 1)]
            libres = [c for c in candidats if not any(x < c < y for x, y in gene)]
            choix = min(libres, key=lambda c: abs(c - cible) + abs(c - lien["bs"]) * 0.5 + abs(c - lien["bt"]) * 0.5)
            lien["couloir"] = choix
            couloirs.append((choix - demi, choix + demi, r1, r2))

    # pistes : chaque montée ou descente a son abscisse dans l'interligne
    # interligne i = espace avant la colonne i
    segments = {i: [] for i in range(nb_rangs + 1)}
    for i, lien in enumerate(liens):
        if lien["couloir"] is None:
            if abs(lien["bs"] - lien["bt"]) > 0.5:
                segments[lien["rs"] + 1].append((i, "p1", lien["bs"], lien["bt"]))
        else:
            if abs(lien["bs"] - lien["couloir"]) > 0.5:
                segments[lien["rs"] + 1].append((i, "p1", lien["bs"], lien["couloir"]))
            if abs(lien["couloir"] - lien["bt"]) > 0.5:
                segments[lien["rt"]].append((i, "p2", lien["couloir"], lien["bt"]))

    def ordonner(liste):
        """Évite que deux traits horizontaux se superposent dans l'interligne."""
        reste = sorted(liste, key=lambda s: (s[3] < s[2], -s[2] if s[3] > s[2] else s[2]))
        fait = []
        while reste:
            for s in reste:
                # s est placé si aucun autre trait restant n'arrive de la gauche à la hauteur où s repart
                if not any(o is not s and abs(o[2] - s[3]) < 6 for o in reste):
                    break
            else:
                s = reste[0]
            reste.remove(s)
            fait.append(s)
        return fait

    zone = {}
    for lien in liens:
        lien["cote"] = "vers" if len(entrants[lien["vers"]]) <= len(sortants[lien["de"]]) else "de"
    encombre = "la" if horizontal else "ha"
    interlignes = {}
    for i in range(nb_rangs + 1):
        adjacents = [x for x in liens if x["couloir"] is None and x["rt"] == i]
        z1 = max([x[encombre] for x in adjacents if x["cote"] == "de"], default=0)
        z2 = max([x[encombre] for x in adjacents if x["cote"] == "vers"], default=0)
        pistes = ordonner(segments[i])
        interlignes[i] = (z1, z2, pistes)
        zone[i] = 26 + z1 + PAS_PISTE * len(pistes) + z2 + 26

    a = 0
    debut = {}
    for r in range(nb_rangs + 1):
        z1, z2, pistes = interlignes[r]
        vide = r in (0, nb_rangs) and not pistes
        for j, (i, cle, _, _) in enumerate(pistes):
            liens[i][cle] = a + 26 + z1 + PAS_PISTE * (j + 0.5)
        a += 0 if vide else max(zone[r], 64 if 0 < r < nb_rangs else 0)
        debut[r] = a
        if r < nb_rangs:
            prof = max(n["da"] for k, n in par_id.items() if rang[k] == r)
            for k, n in par_id.items():
                if rang[k] == r:
                    n["a"] = a + (prof - n["da"]) / 2
            a += prof

    # tracés
    for lien in liens:
        s, t = par_id[lien["de"]], par_id[lien["vers"]]
        fs, ft = (lien["bs"] - s["b"]) / s["db"], (lien["bt"] - t["b"]) / t["db"]
        lien["sortie"] = (1 - point_bord(s["forme"], fs), fs)
        lien["entree"] = (point_bord(t["forme"], ft), ft)
        pts = [(s["a"] + s["da"] * lien["sortie"][0], lien["bs"])]
        if lien.get("p1") is not None:
            pts += [(lien["p1"], lien["bs"]), (lien["p1"], lien["couloir"] if lien["couloir"] is not None else lien["bt"])]
        if lien.get("p2") is not None:
            pts += [(lien["p2"], lien["couloir"]), (lien["p2"], lien["bt"])]
        pts.append((t["a"] + t["da"] * lien["entree"][0], lien["bt"]))
        lien["points"] = pts
        if lien["lignes"]:
            paires = [(p, q) for p, q in zip(pts, pts[1:]) if abs(p[1] - q[1]) < 0.5]
            if lien["couloir"] is not None:
                p, q = max(paires, key=lambda c: abs(c[0][0] - c[1][0]))
            else:
                p, q = paires[-1] if lien["cote"] == "vers" else paires[0]
            lien["pos"] = ((p[0] + q[0]) / 2, p[1])

    # cadres des groupes dans l'axe a
    for g in list(cadres):
        membres = [n for n in noeuds if n.get("groupe") == g]
        a1 = min(n["a"] for n in membres) - (18 if horizontal else ENTETE + 6)
        a2 = max(n["a"] + n["da"] for n in membres) + 18
        if horizontal:
            titre = next(x["label"] for x in spec["groupes"] if x["id"] == g)
            a2 = max(a2, a1 + largeur(titre, 12, True) + 30)
        cadres[g] = (a1, cadres[g][0], a2 - a1, cadres[g][1] - cadres[g][0])

    # retour au repère (x, y)
    def xy(p):
        return p if horizontal else (p[1], p[0])

    for n in noeuds:
        n["x"], n["y"] = xy((n["a"], n["b"]))
    for lien in liens:
        lien["points"] = [xy(p) for p in lien["points"]]
        lien["sortie"], lien["entree"] = xy(lien["sortie"]), xy(lien["entree"])
        if lien["lignes"]:
            lien["pos"] = xy(lien["pos"])
    boites = []
    for g in spec.get("groupes", []):
        if g["id"] in cadres:
            a1, b1, da, db = cadres[g["id"]]
            (x, y), (l, h) = xy((a1, b1)), xy((da, db))
            boites.append({"id": g["id"], "label": g["label"], "x": x, "y": y, "l": l, "h": h})
    return noeuds, liens, boites


# ---------------------------------------------------------------- disposition « sequence »

def disposer_sequence(spec):
    noeuds = [dict(n) for n in spec["noeuds"]]
    liens = [dict(lien) for lien in spec.get("liens", [])]
    rang = {n["id"]: i for i, n in enumerate(noeuds)}
    for n in noeuds:
        n["forme"] = "rect"
        n["titre"] = couper(n["label"], 150, 13, True)
        n["glose"] = couper(n["detail"], 150, 11) if n.get("detail") else []
        l_texte = max([largeur(t, 13, True) for t in n["titre"]] + [largeur(t, 11) for t in n["glose"]])
        n["l"] = math.ceil(max(120, l_texte + 32) / 10) * 10
    tete = max(17 * len(n["titre"]) + 15 * len(n["glose"]) for n in noeuds) + 26
    ecarts = [50] * (len(noeuds) - 1)
    for lien in liens:
        i, j = sorted((rang[lien["de"]], rang[lien["vers"]]))
        lien["lignes"] = couper(lien["label"], 190, 11) if lien.get("label") else []
        l_texte = max((largeur(t, 11) for t in lien["lignes"]), default=0)
        lien["la"], lien["ha"] = l_texte + 8, 14 * len(lien["lignes"])
        if i == j:
            besoin, j = l_texte + 64, i + 1
        else:
            besoin = l_texte + 34
        if j < len(noeuds):
            dispo = sum((noeuds[k]["l"] + noeuds[k + 1]["l"]) / 2 + ecarts[k] for k in range(i, j))
            if besoin > dispo:
                for k in range(i, j):
                    ecarts[k] += (besoin - dispo) / (j - i)
    x = 0
    for k, n in enumerate(noeuds):
        n["x"], n["y"] = x, 0
        n["axe"] = x + n["l"] / 2
        x += n["l"] + (ecarts[k] if k < len(ecarts) else 0)
    y = tete + 24
    axe = {n["id"]: n["axe"] for n in noeuds}
    for lien in liens:
        y += lien["ha"] + 14
        x1, x2 = axe[lien["de"]], axe[lien["vers"]]
        if lien["de"] == lien["vers"]:
            lien["points"] = [(x1, y), (x1 + 38, y), (x1 + 38, y + 22), (x1, y + 22)]
            lien["pos"] = (x1 + 46 + lien["la"] / 2, y + 11)
            y += 22
        else:
            lien["points"] = [(x1, y), (x2, y)]
            lien["pos"] = ((x1 + x2) / 2, y - lien["ha"] / 2 - 3)
        y += 12
    bas = y + 20
    for n in noeuds:
        n["h"], n["tete"] = bas, tete
    for lien in liens:
        lien["sortie"] = (0.5, lien["points"][0][1] / bas)
        lien["entree"] = (0.5, lien["points"][-1][1] / bas)
    return noeuds, liens, []


# ---------------------------------------------------------------- écriture draw.io

def nb(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def texte_html(titre, glose=(), taille=11):
    res = "<br>".join(html.escape(t, quote=False) for t in titre)
    if glose:
        res = f"<b>{res}</b><br><font style=\"font-size: {taille}px\">" + "<br>".join(
            html.escape(t, quote=False) for t in glose) + "</font>"
    return res


def ecrire_drawio(d):
    th = d["theme"]
    base = f"html=1;fontFamily={POLICE};fontColor={th['texte']};"
    fichier = ET.Element("mxfile", host="drawio.py")
    page = ET.SubElement(fichier, "diagram", id="page-1", name=d["titre"] or "Page-1")
    modele = ET.SubElement(page, "mxGraphModel", dx="1000", dy="700", grid="1", gridSize="10", guides="1",
                           tooltips="1", connect="1", arrows="1", fold="1", page="0", pageScale="1",
                           pageWidth=nb(math.ceil(d["l"])), pageHeight=nb(math.ceil(d["h"])), math="0", shadow="0")
    racine = ET.SubElement(modele, "root")
    ET.SubElement(racine, "mxCell", id="0")
    ET.SubElement(racine, "mxCell", id="1", parent="0")

    def boite(ident, valeur, style, x, y, l, h, parent="1"):
        c = ET.SubElement(racine, "mxCell", id=ident, value=valeur, style=style, vertex="1", parent=parent)
        ET.SubElement(c, "mxGeometry", {"x": nb(x), "y": nb(y), "width": nb(l), "height": nb(h), "as": "geometry"})

    if d["titre"]:
        boite("titre", texte_html([d["titre"]]), "text;" + base + "fontSize=18;fontStyle=1;align=left;verticalAlign=middle;",
              MARGE, MARGE - 14, max(200, largeur(d["titre"], 18, True) + 20), 30)
    origine = {}
    for g in d["groupes"]:
        fond, trait = th["groupe"]
        boite("g-" + g["id"], texte_html([g["label"]]),
              f"rounded=1;arcSize=10;absoluteArcSize=1;container=1;collapsible=0;recursiveResize=0;dashed=1;{base}"
              f"fillColor={fond};strokeColor={trait};fontSize=12;fontStyle=1;align=left;verticalAlign=top;spacingLeft=10;spacingTop=4;",
              g["x"], g["y"], g["l"], g["h"])
        origine[g["id"]] = (g["x"], g["y"])
    for n in d["noeuds"]:
        fond, trait = th[TYPES[n.get("type", "service")][1]]
        couleurs = f"fillColor={fond};strokeColor={trait};strokeWidth=1.5;fontSize=13;{base}whiteSpace=wrap;"
        valeur = texte_html(n["titre"], n["glose"]) if n["glose"] else f"<b>{texte_html(n['titre'])}</b>"
        ox, oy = origine.get(n.get("groupe"), (0, 0))
        if d["type"] == "sequence":
            style = (f"shape=umlLifeline;perimeter=lifelinePerimeter;container=1;collapsible=0;recursiveResize=0;"
                     f"rounded=1;size={nb(n['tete'])};{couleurs}")
        else:
            style = STYLES[n["forme"]] + couleurs
        boite("n-" + n["id"], valeur, style, n["x"] - ox, n["y"] - oy, n["l"], n["h"],
              "g-" + n["groupe"] if n.get("groupe") in origine else "1")
    for i, lien in enumerate(d["liens"]):
        (sx, sy), (ex, ey) = lien["sortie"], lien["entree"]
        style = (f"edgeStyle=none;rounded=1;arcSize=10;{base}fontSize=11;strokeColor={th['trait']};strokeWidth=1.5;"
                 f"endArrow=block;endFill=1;endSize=6;labelBackgroundColor=#FFFFFF;"
                 f"exitX={nb(sx)};exitY={nb(sy)};exitDx=0;exitDy=0;exitPerimeter=0;"
                 f"entryX={nb(ex)};entryY={nb(ey)};entryDx=0;entryDy=0;entryPerimeter=0;")
        if lien.get("pointille"):
            style += "dashed=1;"
        c = ET.SubElement(racine, "mxCell", id=f"l-{i + 1}", style=style, edge="1", parent="1",
                          source="n-" + lien["de"], target="n-" + lien["vers"])
        geo = ET.SubElement(c, "mxGeometry", {"relative": "1", "as": "geometry"})
        if len(lien["points"]) > 2:
            liste = ET.SubElement(geo, "Array", {"as": "points"})
            for x, y in lien["points"][1:-1]:
                ET.SubElement(liste, "mxPoint", x=nb(x), y=nb(y))
        if lien["lignes"]:
            # étiquette = cellule enfant, placée le long du trait (-1 = départ, 1 = arrivée)
            pos, decal = position_relative(lien["points"], lien["pos"])
            e = ET.SubElement(racine, "mxCell", id=f"e-{i + 1}", value=texte_html(lien["lignes"]),
                              style=f"edgeLabel;{base}fontSize=11;align=center;verticalAlign=middle;resizable=0;points=[];labelBackgroundColor=#FFFFFF;",
                              vertex="1", connectable="0", parent=f"l-{i + 1}")
            geo = ET.SubElement(e, "mxGeometry", {"x": nb(pos), "y": "0", "relative": "1", "as": "geometry"})
            ET.SubElement(geo, "mxPoint", {"x": nb(decal[0]), "y": nb(decal[1]), "as": "offset"})
    ET.indent(fichier)
    return ET.tostring(fichier, encoding="unicode") + "\n"


def position_relative(points, cible):
    total = sum(math.dist(p, q) for p, q in zip(points, points[1:])) or 1
    parcouru, meilleur = 0.0, None
    for p, q in zip(points, points[1:]):
        long = math.dist(p, q)
        if long:
            t = ((cible[0] - p[0]) * (q[0] - p[0]) + (cible[1] - p[1]) * (q[1] - p[1])) / long ** 2
            t = min(1, max(0, t))
            proche = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
            ecart = math.dist(proche, cible)
            if meilleur is None or ecart < meilleur[0]:
                meilleur = (ecart, (parcouru + t * long) / total * 2 - 1, proche)
        parcouru += long
    _, pos, proche = meilleur
    return pos, (cible[0] - proche[0], cible[1] - proche[1])


# ---------------------------------------------------------------- écriture SVG

def ecrire_svg(d, xml):
    th = d["theme"]
    L, H = math.ceil(d["l"]), math.ceil(d["h"])
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{H}" viewBox="0 0 {L} {H}" '
         f'font-family="{POLICE}, Arial, sans-serif" content="{html.escape(xml, quote=True)}">',
         f'<rect width="{L}" height="{H}" fill="#FFFFFF"/>']

    def texte(x, y, contenu, taille=13, gras=False, ancre="middle"):
        s.append(f'<text x="{nb(x)}" y="{nb(y)}" font-size="{taille}" fill="{th["texte"]}" text-anchor="{ancre}"'
                 + (' font-weight="bold"' if gras else "") + f'>{html.escape(contenu)}</text>')

    def bloc(cx, cy, titre, glose):
        y = cy - (17 * len(titre) + 15 * len(glose)) / 2
        for t in titre:
            texte(cx, y + 13, t, 13, True)
            y += 17
        for t in glose:
            texte(cx, y + 11, t, 11)
            y += 15

    if d["titre"]:
        texte(MARGE, MARGE + 7, d["titre"], 18, True, "start")
    for g in d["groupes"]:
        fond, trait = th["groupe"]
        s.append(f'<rect x="{nb(g["x"])}" y="{nb(g["y"])}" width="{nb(g["l"])}" height="{nb(g["h"])}" rx="8" '
                 f'fill="{fond}" stroke="{trait}" stroke-dasharray="4 3"/>')
        texte(g["x"] + 12, g["y"] + 20, g["label"], 12, True, "start")
    for n in d["noeuds"]:
        fond, trait = th[TYPES[n.get("type", "service")][1]]
        x, y, l, h = n["x"], n["y"], n["l"], n["h"]
        att = f'fill="{fond}" stroke="{trait}" stroke-width="1.5"'
        if d["type"] == "sequence":
            cx = x + l / 2
            s.append(f'<line x1="{nb(cx)}" y1="{nb(y + n["tete"])}" x2="{nb(cx)}" y2="{nb(y + h)}" stroke="{trait}" stroke-width="1.5" stroke-dasharray="5 4"/>')
            s.append(f'<rect x="{nb(x)}" y="{nb(y)}" width="{nb(l)}" height="{nb(n["tete"])}" rx="7" {att}/>')
            bloc(cx, y + n["tete"] / 2, n["titre"], n["glose"])
            continue
        cy = y + h / 2
        f = n["forme"]
        if f == "losange":
            s.append(f'<path d="M{nb(x + l / 2)} {nb(y)}L{nb(x + l)} {nb(y + h / 2)}L{nb(x + l / 2)} {nb(y + h)}L{nb(x)} {nb(y + h / 2)}Z" {att}/>')
        elif f == "hexagone":
            s.append(f'<path d="M{nb(x + 14)} {nb(y)}H{nb(x + l - 14)}L{nb(x + l)} {nb(y + h / 2)}L{nb(x + l - 14)} {nb(y + h)}H{nb(x + 14)}L{nb(x)} {nb(y + h / 2)}Z" {att}/>')
        elif f == "cylindre":
            r = nb(l / 2)
            s.append(f'<path d="M{nb(x)} {nb(y + 9)}A{r} 9 0 0 1 {nb(x + l)} {nb(y + 9)}V{nb(y + h - 9)}A{r} 9 0 0 1 {nb(x)} {nb(y + h - 9)}Z" {att}/>')
            s.append(f'<path d="M{nb(x)} {nb(y + 9)}A{r} 9 0 0 0 {nb(x + l)} {nb(y + 9)}" fill="none" stroke="{trait}" stroke-width="1.5"/>')
            cy += 9
        elif f == "document":
            v = h * 0.16
            s.append(f'<path d="M{nb(x)} {nb(y)}H{nb(x + l)}V{nb(y + h - v)}Q{nb(x + l * .75)} {nb(y + h - 2.6 * v)} {nb(x + l / 2)} {nb(y + h - v)}T{nb(x)} {nb(y + h - v)}Z" {att}/>')
            cy -= v / 2 + 2
        else:
            rx = h / 2 if f == "pilule" else 7
            s.append(f'<rect x="{nb(x)}" y="{nb(y)}" width="{nb(l)}" height="{nb(h)}" rx="{nb(rx)}" {att}/>')
        bloc(x + l / 2, cy, n["titre"], n["glose"])
    for lien in d["liens"]:
        pts = lien["points"]
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        long = math.dist(pts[-2], pts[-1]) or 1
        ux, uy = (x2 - x1) / long, (y2 - y1) / long
        fin = (x2 - ux * 8, y2 - uy * 8)
        chemin = f"M{nb(pts[0][0])} {nb(pts[0][1])}"
        suite = pts[1:-1] + [fin]
        prec = pts[0]
        for i, p in enumerate(suite):
            if i == len(suite) - 1:
                chemin += f"L{nb(p[0])} {nb(p[1])}"
                break
            q = suite[i + 1]
            r = min(5, math.dist(prec, p) / 2, math.dist(p, q) / 2)
            d1, d2 = math.dist(prec, p) or 1, math.dist(p, q) or 1
            avant = (p[0] - (p[0] - prec[0]) / d1 * r, p[1] - (p[1] - prec[1]) / d1 * r)
            apres = (p[0] + (q[0] - p[0]) / d2 * r, p[1] + (q[1] - p[1]) / d2 * r)
            chemin += f"L{nb(avant[0])} {nb(avant[1])}Q{nb(p[0])} {nb(p[1])} {nb(apres[0])} {nb(apres[1])}"
            prec = p
        tirets = ' stroke-dasharray="5 4"' if lien.get("pointille") else ""
        s.append(f'<path d="{chemin}" fill="none" stroke="{th["trait"]}" stroke-width="1.5"{tirets}/>')
        s.append(f'<path d="M{nb(x2)} {nb(y2)}L{nb(x2 - ux * 9 - uy * 4.5)} {nb(y2 - uy * 9 + ux * 4.5)}L{nb(x2 - ux * 9 + uy * 4.5)} {nb(y2 - uy * 9 - ux * 4.5)}Z" fill="{th["trait"]}"/>')
    for lien in d["liens"]:
        if lien["lignes"]:
            cx, cy = lien["pos"]
            s.append(f'<rect x="{nb(cx - lien["la"] / 2 + 2)}" y="{nb(cy - lien["ha"] / 2)}" width="{nb(lien["la"] - 4)}" height="{nb(lien["ha"])}" fill="#FFFFFF"/>')
            y = cy - lien["ha"] / 2
            for t in lien["lignes"]:
                texte(cx, y + 11, t, 11)
                y += 14
    s.append("</svg>")
    return "\n".join(s) + "\n"


# ---------------------------------------------------------------- commandes

def preparer(spec):
    verifier_spec(spec)
    genre = spec.get("type", "flux")
    noeuds, liens, groupes = (disposer_sequence if genre == "sequence" else disposer_flux)(spec)
    titre = str(spec.get("titre", "")).strip()
    xs = [n["x"] for n in noeuds] + [g["x"] for g in groupes] + [p[0] for x in liens for p in x["points"]]
    ys = [n["y"] for n in noeuds] + [g["y"] for g in groupes] + [p[1] for x in liens for p in x["points"]]
    xs2 = [n["x"] + n["l"] for n in noeuds] + [g["x"] + g["l"] for g in groupes] + [p[0] for x in liens for p in x["points"]]
    ys2 = [n["y"] + n["h"] for n in noeuds] + [g["y"] + g["h"] for g in groupes] + [p[1] for x in liens for p in x["points"]]
    for lien in liens:
        if lien["lignes"]:
            xs.append(lien["pos"][0] - lien["la"] / 2)
            xs2.append(lien["pos"][0] + lien["la"] / 2)
            ys.append(lien["pos"][1] - lien["ha"] / 2)
            ys2.append(lien["pos"][1] + lien["ha"] / 2)
    dx, dy = MARGE - min(xs), MARGE - min(ys) + (36 if titre else 0)
    for b in noeuds + groupes:
        b["x"], b["y"] = b["x"] + dx, b["y"] + dy
    for lien in liens:
        lien["points"] = [(x + dx, y + dy) for x, y in lien["points"]]
        if lien["lignes"]:
            lien["pos"] = (lien["pos"][0] + dx, lien["pos"][1] + dy)
    return {
        "type": genre, "titre": titre, "theme": THEMES[spec.get("theme", "mauve")],
        "noeuds": noeuds, "liens": liens, "groupes": groupes,
        "l": max(max(xs2) + dx, MARGE + largeur(titre, 18, True)) + MARGE, "h": max(ys2) + dy + MARGE,
    }


def charger(chemin):
    """Renvoie la liste (nom de page, mxGraphModel) d'un .drawio ou .drawio.svg."""
    racine = ET.fromstring(Path(chemin).read_text(encoding="utf-8-sig"))
    if racine.tag.endswith("svg"):
        if not racine.get("content"):
            raise ErreurSpec("ce SVG ne contient pas de diagramme draw.io")
        racine = ET.fromstring(racine.get("content"))
    if racine.tag == "mxGraphModel":
        return [("Page-1", racine)]
    if racine.tag != "mxfile":
        raise ErreurSpec(f"racine inattendue : {racine.tag}")
    pages = []
    for page in racine.findall("diagram"):
        modele = page.find("mxGraphModel")
        if modele is None:
            brut = zlib.decompress(base64.b64decode((page.text or "").strip()), -15).decode("utf-8")
            modele = ET.fromstring(urllib.parse.unquote(brut))
        pages.append((page.get("name", ""), modele))
    return pages


def cellules(modele):
    """mxCell de la page ; l'id et le texte peuvent être portés par un parent <object>."""
    for e in modele.find("root"):
        if e.tag == "mxCell":
            yield e.get("id"), e.get("value", ""), e
        else:
            c = e.find("mxCell")
            if c is not None:
                yield e.get("id"), e.get("label", ""), c


def texte_brut(valeur):
    sans = re.sub(r"<br\s*/?>|</div>|</p>", " ", valeur or "")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", sans)).split())


def controler(chemin):
    problemes = []
    for nom, modele in charger(chemin):
        if modele.find("root") is None:
            problemes.append(f"{nom} : élément root absent")
            continue
        toutes = list(cellules(modele))
        ids = [i for i, _, _ in toutes]
        for i in sorted({i for i in ids if ids.count(i) > 1}, key=str):
            problemes.append(f"{nom} : id en double {i}")
        connus = set(ids)
        if not {"0", "1"} <= connus:
            problemes.append(f"{nom} : cellules de base 0 et 1 absentes")
        boites = {}
        parents = {i: c.get("parent") for i, _, c in toutes}
        for i, valeur, c in toutes:
            if i == "0":
                continue
            if c.get("parent") not in connus:
                problemes.append(f"{nom} : {i} a un parent inconnu ({c.get('parent')})")
            geo = c.find("mxGeometry")
            if (c.get("edge") or c.get("vertex")) and geo is None:
                problemes.append(f"{nom} : {i} n'a pas de mxGeometry")
                continue
            if c.get("edge") == "1":
                for bout, repere in (("source", "sourcePoint"), ("target", "targetPoint")):
                    if c.get(bout):
                        if c.get(bout) not in connus:
                            problemes.append(f"{nom} : lien {i}, {bout} inconnu ({c.get(bout)})")
                    elif not any(p.get("as") == repere for p in geo.findall("mxPoint")):
                        problemes.append(f"{nom} : lien {i} non attaché côté {bout}")
            elif c.get("vertex") == "1" and geo.get("relative") != "1":
                boites[i] = (float(geo.get("x", 0)), float(geo.get("y", 0)),
                             float(geo.get("width", 0)), float(geo.get("height", 0)), texte_brut(valeur) or i)
        liste = list(boites.items())
        for k, (i, a) in enumerate(liste):
            for j, b in liste[k + 1:]:
                if parents[i] == parents[j] and a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                    problemes.append(f"{nom} : chevauchement entre « {a[4]} » et « {b[4]} »")
    return problemes


def construire(args):
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    sorties = [Path(s) for s in args.sorties]
    for s in sorties:
        if not s.name.endswith((".drawio", ".drawio.svg")):
            raise ErreurSpec(f"extension attendue : .drawio ou .drawio.svg ({s})")
        if s.exists() and not args.remplacer:
            raise ErreurSpec(f"{s} existe déjà. Des retouches manuelles seraient perdues : "
                             "choisir un autre nom, ou --remplacer après accord.")
    d = preparer(spec)
    xml = ecrire_drawio(d)
    for s in sorties:
        s.parent.mkdir(parents=True, exist_ok=True)
        contenu = ecrire_svg(d, xml) if s.name.endswith(".svg") else xml
        with open(s, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenu)
        for p in controler(s):
            print(f"ATTENTION {p}", file=sys.stderr)
        print(f"Créé : {s} ({len(d['noeuds'])} éléments, {len(d['liens'])} liens)")
    if len(d["noeuds"]) > 14:
        print("Conseil : plus de 14 éléments, envisager deux diagrammes.", file=sys.stderr)
    return 0


def verifier(args):
    problemes = controler(args.fichier)
    for p in problemes:
        print(f"- {p}")
    print("Aucun problème détecté." if not problemes else f"{len(problemes)} problème(s).")
    return 1 if problemes else 0


def lire(args):
    for nom, modele in charger(args.fichier):
        toutes = list(cellules(modele))
        textes = {i: texte_brut(v) for i, v, _ in toutes}
        liens = {i for i, _, c in toutes if c.get("edge") == "1"}
        etiquettes = {}
        for i, _, c in toutes:
            if c.get("parent") in liens:
                etiquettes.setdefault(c.get("parent"), []).append(textes[i])
        print(f"# Page : {nom}\n\n## Éléments")
        for i, _, c in toutes:
            if c.get("vertex") == "1" and c.get("parent") not in liens:
                dans = f" (dans {c.get('parent')})" if c.get("parent") not in ("0", "1") else ""
                print(f"- {i} : {textes[i] or '(sans texte)'}{dans}")
        print("\n## Liens")
        for i, _, c in toutes:
            if i in liens:
                label = " ".join([textes[i]] + etiquettes.get(i, [])).strip()
                print(f"- {i} : {textes.get(c.get('source')) or c.get('source') or '?'} -> "
                      f"{textes.get(c.get('target')) or c.get('target') or '?'}" + (f" [{label}]" if label else ""))
        print()
    return 0


def main(argv=None):
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Construit, vérifie et lit des diagrammes draw.io.")
    sous = p.add_subparsers(dest="commande", required=True)
    c = sous.add_parser("construire", help="spec JSON vers .drawio et/ou .drawio.svg")
    c.add_argument("spec")
    c.add_argument("sorties", nargs="+")
    c.add_argument("--remplacer", action="store_true", help="autorise l'écrasement des sorties")
    c.set_defaults(action=construire)
    for nom, action, aide in (("verifier", verifier, "contrôle un fichier"), ("lire", lire, "liste éléments et liens")):
        c = sous.add_parser(nom, help=aide)
        c.add_argument("fichier")
        c.set_defaults(action=action)
    args = p.parse_args(argv)
    try:
        return args.action(args)
    except (ErreurSpec, OSError, ValueError, ET.ParseError, zlib.error) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
