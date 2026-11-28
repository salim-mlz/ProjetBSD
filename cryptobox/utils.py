"""Normalisation des messages selon les conventions du TP.

Convention : lettres MAJUSCULES A-Z uniquement, sans espaces, sans accents,
sans chiffres ni ponctuation.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Table des accents écrite à la main (aucun module externe)
_ACCENTS = {}
for _base, _variantes in {
    "A": "ÀÁÂÃÄÅ",
    "C": "Ç",
    "E": "ÈÉÊË",
    "I": "ÌÍÎÏ",
    "N": "Ñ",
    "O": "ÒÓÔÕÖ",
    "U": "ÙÚÛÜ",
    "Y": "ÝŸ",
}.items():
    for _v in _variantes:
        _ACCENTS[_v] = _base
_ACCENTS.update({"Œ": "OE", "Æ": "AE", "ß": "SS"})


def normaliser(texte: str) -> str:
    """Majuscules, accents retirés, tout caractère hors A-Z supprimé.

    >>> normaliser("Été, c'est l'œuvre n°1 !")
    'ETECESTLOEUVREN'
    """
    resultat = []
    for caractere in texte.upper():
        for lettre in _ACCENTS.get(caractere, caractere):
            if "A" <= lettre <= "Z":
                resultat.append(lettre)
    return "".join(resultat)


def majuscules_sans_accents(texte: str) -> str:
    """Majuscules et accents retirés ; tout le reste (espaces, chiffres, ponctuation,
    retours à la ligne) est conservé tel quel. Convention de Vigenère.

    >>> majuscules_sans_accents("Clé à l'école")
    "CLE A L'ECOLE"
    """
    resultat = []
    for caractere in texte.upper():
        if "̀" <= caractere <= "ͯ":   # accent isolé (forme décomposée) : on l'ignore
            continue
        resultat.append(_ACCENTS.get(caractere, caractere))
    return "".join(resultat)


def indice(lettre: str) -> int:
    """A -> 0, B -> 1, ..., Z -> 25."""
    return ord(lettre) - 65


def lettre(i: int) -> str:
    """0 -> A, 1 -> B, ..., 25 -> Z (i est pris modulo 26)."""
    return chr(i % 26 + 65)
