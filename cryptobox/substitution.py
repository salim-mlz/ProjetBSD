"""Substitution mono-alphabétique.

La clé est un alphabet de 26 lettres : A est remplacé par la 1re lettre de la clé,
B par la 2e, etc.
"""

import random

from .utils import ALPHABET, indice, normaliser


def generer_cle() -> str:
    """Clé aléatoire (permutation des 26 lettres, sans lettre qui reste en place).

    Mélange de Fisher-Yates écrit à la main.
    """
    hasard = random.SystemRandom()
    lettres = list(ALPHABET)
    while True:
        for i in range(25, 0, -1):
            j = hasard.randrange(i + 1)
            lettres[i], lettres[j] = lettres[j], lettres[i]
        if all(a != b for a, b in zip(ALPHABET, lettres)):
            return "".join(lettres)


def valider_cle(cle: str) -> str:
    """Retourne la clé normalisée ou lève ValueError si ce n'est pas une permutation de A-Z."""
    cle = normaliser(cle)
    if len(cle) != 26 or len(set(cle)) != 26:
        raise ValueError(
            "La clé doit contenir exactement les 26 lettres de l'alphabet, "
            "chacune une seule fois."
        )
    return cle


def inverser_cle(cle: str) -> str:
    """Clé de déchiffrement : la lettre qui a donné la lettre n° i du chiffré."""
    cle = valider_cle(cle)
    inverse = [""] * 26
    for position, c in enumerate(cle):
        inverse[indice(c)] = ALPHABET[position]
    return "".join(inverse)


def chiffrer(message: str, cle: str) -> str:
    cle = valider_cle(cle)
    return "".join(cle[indice(c)] for c in normaliser(message))


def dechiffrer(message: str, cle: str) -> str:
    inverse = inverser_cle(cle)
    return "".join(inverse[indice(c)] for c in normaliser(message))
