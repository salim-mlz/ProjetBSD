"""Enquête « L'interro a fuité » : à qui appartient la trace de doigt ?

Étapes (voir le README) :
  1. charger la trace et les empreintes des suspects (un fichier image par suspect) ;
  2. calculer pour chacune un score de ressemblance avec la trace (programme de l'énoncé) ;
  3. si un score dépasse le seuil (0,60), c'est le coupable : sa clé est la clé de Vigenère ;
     sinon la réponse est INCONNU ;
  4. déchiffrer le message avec cette clé et lire le code.

Nécessite OpenCV : pip install opencv-python
(l'import est fait au dernier moment : le reste de CryptoBox fonctionne sans OpenCV).

Utilisation :
    python -m cryptobox.enquete trace.png dossier_empreintes --message message.txt
"""

import argparse
import glob
import os
import re
import sys
from typing import List, NamedTuple, Optional

from . import vigenere

SEUIL = 0.60
EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp")


class Suspect(NamedTuple):
    fichier: str            # chemin de l'image
    team: Optional[int]     # numéro de team (None s'il n'est pas dans le nom du fichier)
    cle: str                # clé de la team, en majuscules


class ResultatScore(NamedTuple):
    suspect: Suspect
    score: float


class Localisation(NamedTuple):
    score: float
    angle: int              # rotation de la trace qui donne le meilleur score (degrés)
    x: int                  # position du meilleur appariement, dans l'empreinte réduite de moitié
    y: int


class Enquete(NamedTuple):
    classement: List[ResultatScore]   # tous les suspects, du score le plus haut au plus bas
    seuil: float
    coupable: Optional[ResultatScore]
    clair: Optional[str]              # message déchiffré (None si personne n'est le coupable)
    reponse: str                      # le code, ou INCONNU


# ---------------------------------------------------------------------------
# OpenCV et chargement des images
# ---------------------------------------------------------------------------
def _cv2():
    try:
        import cv2
    except ImportError:
        raise ImportError("OpenCV est nécessaire pour l'enquête : pip install opencv-python")
    return cv2


def charger_image(chemin: str):
    """Image en niveaux de gris (comme demandé par l'énoncé : cv2.imread(fichier, 0))."""
    image = _cv2().imread(chemin, 0)
    if image is None:
        raise ValueError(f"Image illisible ou introuvable : {chemin}")
    return image


def lire_nom_suspect(chemin: str):
    """Déduit (team, clé) du nom de fichier.

    'team25_FRAMBOISE.png' -> (25, 'FRAMBOISE') ; 'tam51_CUMIN.png' -> (51, 'CUMIN') ;
    'ACACIA.png' (numéro de team inconnu) -> (None, 'ACACIA').
    """
    nom = os.path.splitext(os.path.basename(chemin))[0]
    m = re.match(r"^(?:team|tam)[-_ ]?(\d+)[-_ ](.+)$", nom, re.IGNORECASE)
    team, cle = (int(m.group(1)), m.group(2)) if m else (None, nom)
    cle = "".join(c for c in cle.upper() if "A" <= c <= "Z")
    if not cle:
        raise ValueError(f"Impossible de déduire la clé du nom de fichier : {chemin}")
    return team, cle


def charger_suspects(dossier: str) -> List[Suspect]:
    fichiers = sorted(f for f in glob.glob(os.path.join(dossier, "*"))
                      if f.lower().endswith(EXTENSIONS))
    if not fichiers:
        raise ValueError(f"Aucune image d'empreinte dans le dossier : {dossier}")
    return [Suspect(f, *lire_nom_suspect(f)) for f in fichiers]


# ---------------------------------------------------------------------------
# Le score de l'énoncé
# ---------------------------------------------------------------------------
def localiser(trace, empreinte) -> Localisation:
    """Programme de score de l'énoncé, qui retourne aussi OÙ et sous quel angle la trace a été trouvée.

    Principe : on réduit les deux images de moitié, on fait tourner la trace de -60° à +60°
    (par pas de 3°), on garde son centre (le fond gris autour fausserait le score) et on le
    fait glisser sur l'empreinte (matchTemplate). Le score est la meilleure corrélation
    normalisée obtenue, entre -1 et 1.
    """
    cv2 = _cv2()
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = Localisation(-1.0, 0, 0, 0)
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maximum, _, position = cv2.minMaxLoc(res)
        if maximum > meilleur.score:
            meilleur = Localisation(float(maximum), angle, position[0], position[1])
    return meilleur


def score(trace, empreinte) -> float:
    """Score de ressemblance entre la trace et une empreinte (voir `localiser`)."""
    return localiser(trace, empreinte).score


# ---------------------------------------------------------------------------
# Comparaison de tous les suspects
# ---------------------------------------------------------------------------
def comparer(chemin_trace: str, dossier: str) -> List[ResultatScore]:
    """Score de chaque suspect avec la trace, trié du plus haut au plus bas."""
    trace = charger_image(chemin_trace)
    resultats = [ResultatScore(s, score(trace, charger_image(s.fichier)))
                 for s in charger_suspects(dossier)]
    resultats.sort(key=lambda r: r.score, reverse=True)
    return resultats


def trouver_coupable(classement: List[ResultatScore], seuil: float = SEUIL) -> Optional[ResultatScore]:
    """Le meilleur score s'il dépasse le seuil, sinon None (personne n'a ce doigt).

    Un « faux jumeau » (empreinte ressemblante) a un score plus bas que le vrai coupable :
    on garde donc toujours le score le plus haut.
    """
    if classement and classement[0].score > seuil:
        return classement[0]
    return None


def extraire_code(phrase: str) -> Optional[str]:
    """Le mot qui suit « LE CODE EST » (les retours à la ligne ne comptent pas)."""
    texte = " ".join(phrase.upper().split())
    m = re.search(r"LE CODE EST\s+([A-Z0-9_\-]+)", texte)
    return m.group(1) if m else None


def enqueter(chemin_trace: str, dossier: str, message: str, seuil: float = SEUIL) -> Enquete:
    """Toute l'enquête : scores, coupable, déchiffrement, réponse."""
    classement = comparer(chemin_trace, dossier)
    coupable = trouver_coupable(classement, seuil)
    if coupable is None:
        return Enquete(classement, seuil, None, None, "INCONNU")
    clair = vigenere.dechiffrer(message, coupable.suspect.cle)
    return Enquete(classement, seuil, coupable, clair, extraire_code(clair) or clair)


# ---------------------------------------------------------------------------
# Affichage
# ---------------------------------------------------------------------------
def tableau(classement: List[ResultatScore], seuil: float = SEUIL) -> str:
    """Tableau Markdown de tous les scores (pour le README)."""
    lignes = ["| Rang | Team | Clé | Score | > seuil |", "|---|---|---|---|---|"]
    for rang, r in enumerate(classement, start=1):
        team = r.suspect.team if r.suspect.team is not None else "?"
        lignes.append(f"| {rang} | {team} | {r.suspect.cle} | {r.score:.4f} | "
                      f"{'**oui**' if r.score > seuil else 'non'} |")
    return "\n".join(lignes)


def annoter(chemin_trace: str, chemin_empreinte: str, chemin_sortie: str) -> Localisation:
    """Dessine sur l'empreinte du coupable l'endroit où la trace a été prise.

    Rectangle rouge : la zone (le centre de la trace) qui a été comparée.
    Contour orange  : la trace entière, remise à l'orientation de l'empreinte.
    """
    cv2 = _cv2()
    import numpy as np

    trace, empreinte = charger_image(chemin_trace), charger_image(chemin_empreinte)
    loc = localiser(trace, empreinte)

    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    h, w = t.shape
    haut, bas, gauche, droite = h // 4, 3 * h // 4, w // 4, 3 * w // 4

    # Contour de la trace entière : on lui applique la même rotation que dans le score,
    # puis on la décale à l'endroit trouvé (le centre de la trace est en (gauche, haut) -> (x, y)).
    M = cv2.getRotationMatrix2D((w / 2, h / 2), loc.angle, 1)
    coins = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float64).reshape(-1, 1, 2)
    coins = cv2.transform(coins, M).reshape(-1, 2) + np.array([loc.x - gauche, loc.y - haut])
    polygone = np.round(coins * 2).astype(np.int32).reshape(-1, 1, 2)    # retour à la taille réelle

    image = cv2.cvtColor(empreinte, cv2.COLOR_GRAY2BGR)
    cv2.polylines(image, [polygone], True, (0, 140, 255), 2)
    cv2.rectangle(image, (loc.x * 2, loc.y * 2),
                  ((loc.x + droite - gauche) * 2, (loc.y + bas - haut) * 2), (0, 0, 255), 3)

    bandeau = [f"Zone de la trace (score {loc.score:.2f}, rotation {loc.angle} deg)",
               "Rouge : centre compare - Orange : trace entiere"]
    image = cv2.copyMakeBorder(image, 56, 0, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    for i, ligne in enumerate(bandeau):
        cv2.putText(image, ligne, (8, 22 + 22 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1,
                    cv2.LINE_AA)
    if not cv2.imwrite(chemin_sortie, image):
        raise ValueError(f"Impossible d'écrire l'image : {chemin_sortie}")
    return loc


def montage(chemin_trace: str, suspects: List[Suspect], chemin_sortie: str) -> None:
    """Image qui montre, pour chaque suspect, la zone de l'empreinte qui ressemble le plus
    au centre de la trace (à gauche : la trace remise à l'orientation, à droite : l'empreinte)."""
    cv2 = _cv2()
    import numpy as np

    trace = charger_image(chemin_trace)
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    h, w = t.shape
    lignes = []
    for s in suspects:
        empreinte = cv2.resize(charger_image(s.fichier), None, fx=0.5, fy=0.5)
        loc = localiser(trace, charger_image(s.fichier))
        M = cv2.getRotationMatrix2D((w / 2, h / 2), loc.angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        morceau = empreinte[loc.y:loc.y + centre.shape[0], loc.x:loc.x + centre.shape[1]]
        paire = cv2.resize(np.hstack([centre, morceau]), None, fx=2.5, fy=2.5,
                           interpolation=cv2.INTER_CUBIC)
        paire = cv2.copyMakeBorder(paire, 30, 0, 0, 0, cv2.BORDER_CONSTANT, value=255)
        cv2.putText(paire, f"{s.cle}  score {loc.score:.2f}  (gauche : trace, droite : empreinte)",
                    (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, 0, 1, cv2.LINE_AA)
        lignes.append(paire)
    if not cv2.imwrite(chemin_sortie, np.vstack(lignes)):
        raise ValueError(f"Impossible d'écrire l'image : {chemin_sortie}")


# ---------------------------------------------------------------------------
# Ligne de commande
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m cryptobox.enquete",
        description="Retrouve à qui appartient une trace de doigt et déchiffre le message.")
    parser.add_argument("trace", help="image de la trace")
    parser.add_argument("dossier", help="dossier des empreintes (team25_FRAMBOISE.png, ACACIA.png...)")
    parser.add_argument("--message", help="fichier texte du message chiffré avec Vigenère")
    parser.add_argument("--seuil", type=float, default=SEUIL, help=f"seuil du coupable (défaut {SEUIL})")
    parser.add_argument("--annoter", metavar="SORTIE.png",
                        help="enregistre l'empreinte du coupable annotée (où la trace a été prise)")
    parser.add_argument("--montage", metavar="SORTIE.png",
                        help="enregistre une image qui compare la trace aux 3 meilleurs suspects")
    args = parser.parse_args(argv)

    try:
        message = ""
        if args.message:
            with open(args.message, encoding="utf-8") as f:
                message = f.read()
        resultat = enqueter(args.trace, args.dossier, message, args.seuil)
        print(tableau(resultat.classement, resultat.seuil))
        print()
        if resultat.coupable is None:
            print(f"Aucun score ne dépasse {resultat.seuil} : personne n'a ce doigt.")
        else:
            s = resultat.coupable.suspect
            print(f"Coupable : clé {s.cle} (team {s.team if s.team is not None else '?'}), "
                  f"score {resultat.coupable.score:.4f}")
            if args.message:
                print("Message déchiffré :")
                print(resultat.clair)
            if args.annoter:
                annoter(args.trace, s.fichier, args.annoter)
                print(f"Empreinte annotée enregistrée : {args.annoter}")
        if args.montage:
            montage(args.trace, [r.suspect for r in resultat.classement[:3]], args.montage)
            print(f"Montage enregistré : {args.montage}")
        if args.message or resultat.coupable is None:
            print(f"\nRéponse : {resultat.reponse}")
    except (ValueError, ImportError, OSError) as erreur:
        print("Erreur :", erreur, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
