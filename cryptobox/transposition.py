"""Transposition par colonnes avec mot-clé.

Chiffrement :
  1. le message est écrit en lignes sous le mot-clé (dernière ligne complétée par des X) ;
  2. les colonnes sont numérotées dans l'ordre alphabétique des lettres du mot-clé
     (à lettre égale, la colonne de gauche passe d'abord) ;
  3. chaque colonne est lue de haut en bas, dans cet ordre.

Au déchiffrement, les X de remplissage restent présents en fin de message.
"""

from .utils import normaliser

REMPLISSAGE = "X"


def _mot_et_ordre(motcle: str):
    mot = normaliser(motcle)
    if not mot:
        raise ValueError("Le mot-clé doit contenir au moins une lettre.")
    ordre = sorted(range(len(mot)), key=lambda i: (mot[i], i))
    return mot, ordre


def chiffrer(message: str, motcle: str) -> str:
    mot, ordre = _mot_et_ordre(motcle)
    n = len(mot)
    clair = normaliser(message)
    if len(clair) % n:
        clair += REMPLISSAGE * (n - len(clair) % n)
    # clair[i::n] = la colonne i lue de haut en bas
    return "".join(clair[i::n] for i in ordre)


def dechiffrer(message: str, motcle: str) -> str:
    mot, ordre = _mot_et_ordre(motcle)
    n = len(mot)
    chiffre = normaliser(message)
    if len(chiffre) % n:
        raise ValueError(
            f"Le message chiffré fait {len(chiffre)} lettres : ce n'est pas un multiple "
            f"de la longueur du mot-clé ({n})."
        )
    hauteur = len(chiffre) // n
    colonnes = [""] * n
    for rang, i in enumerate(ordre):
        colonnes[i] = chiffre[rang * hauteur:(rang + 1) * hauteur]
    return "".join(colonnes[i][ligne] for ligne in range(hauteur) for i in range(n))


def tableau(message_clair: str, motcle: str) -> str:
    """Tableau de transposition en texte : mot-clé, numéros de colonnes, lignes du message."""
    mot, ordre = _mot_et_ordre(motcle)
    n = len(mot)
    clair = normaliser(message_clair)
    if len(clair) % n:
        clair += REMPLISSAGE * (n - len(clair) % n)

    numero = [0] * n
    for rang, i in enumerate(ordre, start=1):
        numero[i] = rang

    lignes = [
        " ".join(f"{c:^3}" for c in mot),
        " ".join(f"{r:^3}" for r in numero),
        "-" * (4 * n - 1),
    ]
    for debut in range(0, len(clair), n):
        lignes.append(" ".join(f"{c:^3}" for c in clair[debut:debut + n]))
    return "\n".join(lignes)
