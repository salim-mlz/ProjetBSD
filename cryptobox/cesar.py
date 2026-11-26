"""Chiffrement de César : C = (M + k) mod 26."""

from typing import NamedTuple

from . import langue as _langue
from .utils import indice, lettre, normaliser

# Un résultat est jugé fiable si le message est assez long ET si le meilleur score
# se détache nettement du deuxième (seuils calibrés sur des messages courts).
LONGUEUR_MIN_FIABLE = 12
SEUIL_FIABILITE = 0.4


class ResultatForceBrute(NamedTuple):
    cle: int        # le décalage k retrouvé
    clair: str      # le message déchiffré avec cette clé
    fiable: bool    # False si le message est trop court pour trancher


def chiffrer(message: str, k: int) -> str:
    """C = (M + k) mod 26, lettre par lettre."""
    return "".join(lettre(indice(c) + k) for c in normaliser(message))


def dechiffrer(message: str, k: int) -> str:
    """M = (C - k) mod 26."""
    return chiffrer(message, -k)


def force_brute(message_chiffre: str, langue: str = "fr") -> ResultatForceBrute:
    """Teste les 25 clés (k = 1 à 25) et ne retourne que la plus plausible.

    `langue` : "fr", "en" ou "auto".
    """
    chiffre = normaliser(message_chiffre)
    if not chiffre:
        raise ValueError("Le message ne contient aucune lettre A-Z.")

    candidats = []
    for k in range(1, 26):
        clair = dechiffrer(chiffre, k)
        candidats.append((_langue.score(clair, langue), k, clair))
    candidats.sort(reverse=True)

    (meilleur, k, clair), (second, _, _) = candidats[0], candidats[1]
    fiable = len(chiffre) >= LONGUEUR_MIN_FIABLE and (meilleur - second) >= SEUIL_FIABILITE
    return ResultatForceBrute(k, clair, fiable)
