"""Reconnaissance statistique d'une langue (utilisée par la force brute).

Le message est sans espaces : on ne peut donc pas chercher des mots. On combine
 1. la fréquence des lettres (log-vraisemblance moyenne) ;
 2. la proportion de bigrammes très courants dans la langue.
"""

import math

from .utils import normaliser

# Fréquences des lettres (en %)
_FREQ = {
    "fr": [7.636, 0.901, 3.260, 3.669, 14.715, 1.066, 0.866, 0.737, 7.529, 0.613,
           0.049, 5.456, 2.968, 7.095, 5.796, 2.521, 1.362, 6.693, 7.948, 7.244,
           6.311, 1.838, 0.074, 0.427, 0.128, 0.326],
    "en": [8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153,
           0.772, 4.025, 2.406, 6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056,
           2.758, 0.978, 2.360, 0.150, 1.974, 0.074],
}

# Bigrammes les plus fréquents
_BIGRAMMES = {
    "fr": set("ES LE EN DE RE NT ON ER TE SE ET EL QU AN NE OU AI TI ME IT LA UE IN EM".split()),
    "en": set("TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT AL AR ST TO NT NG".split()),
}

LANGUES = ("fr", "en")

_LOG_FREQ = {
    langue: [math.log(f / 100.0) for f in freqs] for langue, freqs in _FREQ.items()
}

POIDS_BIGRAMMES = 4.0


def score(texte: str, langue: str = "fr") -> float:
    """Plus le score est haut, plus `texte` ressemble à la langue demandée.

    `langue` : "fr", "en" ou "auto" (meilleur score des deux).
    """
    texte = normaliser(texte)
    if not texte:
        return float("-inf")
    if langue == "auto":
        return max(score(texte, l) for l in LANGUES)
    if langue not in LANGUES:
        raise ValueError(f"Langue inconnue : {langue!r} (choisir parmi fr, en, auto).")

    log_freq = _LOG_FREQ[langue]
    unigrammes = sum(log_freq[ord(c) - 65] for c in texte) / len(texte)
    if len(texte) > 1:
        bigrammes = _BIGRAMMES[langue]
        trouves = sum(1 for i in range(len(texte) - 1) if texte[i:i + 2] in bigrammes)
        proportion = trouves / (len(texte) - 1)
    else:
        proportion = 0.0
    return unigrammes + POIDS_BIGRAMMES * proportion
