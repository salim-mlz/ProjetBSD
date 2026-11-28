"""Chiffre de Vigenère et casseur automatique.

Partie A : chiffrer / dechiffrer
    * texte en majuscules, accents retirés ;
    * espaces, chiffres et ponctuation sont recopiés tels quels ;
    * la clé n'avance que sur les lettres.

Partie B : casser (longueur de clé connue) et casser_longueur_inconnue (bonus)
    Méthode : on découpe les lettres en L colonnes ; chaque colonne a été chiffrée
    avec un seul décalage (César). La lettre la plus fréquente d'une colonne est
    un E chiffré, donc décalage = lettre - E.
"""

from typing import NamedTuple

from . import langue as _langue
from .utils import indice, lettre, majuscules_sans_accents, normaliser

# Un texte dont le score statistique dépasse ce seuil est jugé lisible en français
# (un texte français tourne autour de -2.0, un texte aléatoire autour de -3.2).
SEUIL_LISIBLE = -2.7
# Pour le bonus : on garde la plus petite longueur dont le score est proche du meilleur
MARGE_LONGUEUR = 0.15


# ---------------------------------------------------------------------------
# Partie A : chiffrement / déchiffrement
# ---------------------------------------------------------------------------
def valider_cle(cle: str) -> str:
    """Clé normalisée (lettres A-Z uniquement) ou ValueError."""
    cle = normaliser(cle)
    if not cle:
        raise ValueError("La clé doit contenir au moins une lettre.")
    return cle


def _appliquer(texte: str, cle: str, sens: int) -> str:
    """sens = +1 pour chiffrer, -1 pour déchiffrer."""
    cle = valider_cle(cle)
    resultat = []
    position = 0  # nombre de lettres déjà traitées : la clé n'avance que sur les lettres
    for c in majuscules_sans_accents(texte):
        if "A" <= c <= "Z":
            decalage = indice(cle[position % len(cle)])
            resultat.append(lettre(indice(c) + sens * decalage))
            position += 1
        else:
            resultat.append(c)
    return "".join(resultat)


def chiffrer(texte: str, cle: str) -> str:
    """C = (M + K) mod 26, lettre par lettre, la clé se répétant."""
    return _appliquer(texte, cle, +1)


def dechiffrer(texte: str, cle: str) -> str:
    """M = (C - K) mod 26."""
    return _appliquer(texte, cle, -1)


# ---------------------------------------------------------------------------
# Partie B : casseur
# ---------------------------------------------------------------------------
class ResultatCasseur(NamedTuple):
    longueur: int   # longueur de clé utilisée
    cle: str        # clé retrouvée
    clair: str      # texte déchiffré avec cette clé
    lisible: bool   # le texte ressemble-t-il à du français ?


def decouper_colonnes(texte_chiffre: str, longueur: int):
    """Garde seulement les lettres, puis les répartit en `longueur` colonnes :
    lettres 1, 1+L, 1+2L... dans la colonne 1 ; 2, 2+L... dans la colonne 2 ; etc."""
    if longueur < 1:
        raise ValueError("La longueur de la clé doit être au moins 1.")
    lettres = normaliser(texte_chiffre)
    if len(lettres) < longueur:
        raise ValueError("Le texte est trop court pour cette longueur de clé.")
    return [lettres[i::longueur] for i in range(longueur)]


def lettre_la_plus_frequente(colonne: str) -> str:
    """Lettre qui apparaît le plus souvent (à égalité, la première dans l'alphabet)."""
    compteurs = [0] * 26
    for c in colonne:
        compteurs[indice(c)] += 1
    return lettre(compteurs.index(max(compteurs)))


def casser(texte_chiffre: str, longueur: int) -> str:
    """Retrouve la clé d'un texte français chiffré, connaissant sa longueur."""
    cle = []
    for colonne in decouper_colonnes(texte_chiffre, longueur):
        plus_frequente = lettre_la_plus_frequente(colonne)    # c'est un E chiffré
        decalage = (indice(plus_frequente) - indice("E")) % 26
        cle.append(lettre(decalage))                          # lettre de rang `decalage`
    return "".join(cle)


def casser_et_dechiffrer(texte_chiffre: str, longueur: int) -> ResultatCasseur:
    """Casse la clé puis déchiffre le texte pour vérifier qu'il est lisible."""
    cle = casser(texte_chiffre, longueur)
    clair = dechiffrer(texte_chiffre, cle)
    return ResultatCasseur(longueur, cle, clair, _langue.score(clair, "fr") >= SEUIL_LISIBLE)


def casser_longueur_inconnue(texte_chiffre: str, mini: int = 2, maxi: int = 10) -> ResultatCasseur:
    """Bonus : essaie les longueurs mini..maxi et garde la plus petite qui donne un texte lisible.

    On compare les scores de lisibilité : une longueur multiple de la vraie longueur est
    aussi lisible, d'où le choix de la plus petite dont le score est proche du meilleur.
    """
    essais = []
    for longueur in range(mini, maxi + 1):
        if len(normaliser(texte_chiffre)) < longueur:
            break
        resultat = casser_et_dechiffrer(texte_chiffre, longueur)
        essais.append((_langue.score(resultat.clair, "fr"), resultat))
    if not essais:
        raise ValueError("Le texte est trop court.")
    meilleur = max(score for score, _ in essais)
    for score, resultat in essais:          # du plus court au plus long
        if score >= meilleur - MARGE_LONGUEUR:
            return resultat
    raise AssertionError("inatteignable")
