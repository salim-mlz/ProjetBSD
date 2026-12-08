"""Empreintes SHA-256 (avec la bibliothèque standard hashlib).

    * empreinte d'un texte
    * empreinte d'un fichier (lu par morceaux : fonctionne même pour un gros fichier)
    * comparaison de deux fichiers
    * bonus : retrouver un mot de passe court à partir de son empreinte (force brute)
"""

import hashlib
import itertools

from .utils import ALPHABET

TAILLE_BLOC = 64 * 1024


def sha256_texte(texte: str) -> str:
    """Empreinte SHA-256 (64 caractères hexadécimaux) d'un texte, encodé en UTF-8."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin: str) -> str:
    """Empreinte SHA-256 du contenu d'un fichier."""
    h = hashlib.sha256()
    try:
        with open(chemin, "rb") as f:
            for bloc in iter(lambda: f.read(TAILLE_BLOC), b""):
                h.update(bloc)
    except OSError as erreur:
        raise ValueError(f"Fichier illisible ({chemin!r}) : {erreur.strerror or erreur}")
    return h.hexdigest()


def comparer_fichiers(chemin1: str, chemin2: str):
    """Retourne (identiques, empreinte1, empreinte2)."""
    e1, e2 = sha256_fichier(chemin1), sha256_fichier(chemin2)
    return e1 == e2, e1, e2


def valider_empreinte(empreinte: str) -> str:
    """Empreinte en minuscules, ou ValueError si ce n'est pas 64 caractères hexadécimaux."""
    empreinte = empreinte.strip().lower()
    if len(empreinte) != 64 or any(c not in "0123456789abcdef" for c in empreinte):
        raise ValueError("Une empreinte SHA-256 fait 64 caractères hexadécimaux (0-9, a-f).")
    return empreinte


def casser_mot_de_passe(empreinte: str, longueur: int = 4):
    """Essaie AAAA, AAAB... ZZZZ et retourne le mot dont l'empreinte est `empreinte`
    (ou None s'il n'y en a pas)."""
    empreinte = valider_empreinte(empreinte)
    for lettres in itertools.product(ALPHABET, repeat=longueur):
        mot = "".join(lettres)
        if sha256_texte(mot) == empreinte:
            return mot
    return None
