"""RSA jouet, codé à la main (aucune bibliothèque RSA, pas de pow(m, e, n)).

Principe :
    clé publique (n, e), clé privée (n, d)
    n = p * q,  φ = (p - 1) * (q - 1),  e * d ≡ 1 (mod φ)
    chiffrer :   c = m^e mod n
    déchiffrer : m = c^d mod n

Pour les mots : A = 0 ... Z = 25, chaque lettre est chiffrée seule, donc un mot de
8 lettres donne 8 nombres. Il faut n > 25 pour que toutes les lettres soient distinguables.
"""

from typing import NamedTuple

from .utils import indice, lettre, normaliser


class Cles(NamedTuple):
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int


# ---------------------------------------------------------------------------
# 1) Fabriquer les clés
# ---------------------------------------------------------------------------
def est_premier(x: int) -> bool:
    """Test naïf : aucun diviseur entre 2 et √x."""
    if x < 2:
        return False
    i = 2
    while i * i <= x:
        if x % i == 0:
            return False
        i += 1
    return True


def verifier_e(e: int, phi: int) -> bool:
    """e est valide si aucun nombre de 2 à e ne divise à la fois e et φ."""
    for i in range(2, e + 1):
        if e % i == 0 and phi % i == 0:
            return False
    return True


def trouver_d(e: int, phi: int) -> int:
    """Essaie d = 1, 2, 3... jusqu'à (e × d) mod φ = 1."""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError(f"Aucun d ne convient pour e = {e} et φ = {phi}.")


def calculer_cles(p: int, q: int, e: int) -> Cles:
    """À partir de p, q et e : calcule n, φ puis d (avec toutes les vérifications)."""
    if not est_premier(p) or not est_premier(q):
        raise ValueError("p et q doivent être des nombres premiers.")
    if p == q:
        raise ValueError("p et q doivent être différents.")
    n = p * q
    if n <= 25:
        raise ValueError(f"n = {n} est trop petit : il faut n > 25 pour chiffrer les lettres.")
    phi = (p - 1) * (q - 1)
    if not 1 < e < phi:
        raise ValueError(f"e doit vérifier 1 < e < φ (ici φ = {phi}).")
    if not verifier_e(e, phi):
        raise ValueError(f"e = {e} n'est pas valide : il a un diviseur commun avec φ = {phi}.")
    return Cles(p, q, n, phi, e, trouver_d(e, phi))


# ---------------------------------------------------------------------------
# 2) Puissance modulaire, chiffrement, déchiffrement
# ---------------------------------------------------------------------------
def puissance_mod(m: int, e: int, n: int) -> int:
    """m^e mod n : r = 1, puis e fois r = (r × m) mod n."""
    if e < 0:
        raise ValueError("L'exposant doit être positif.")
    if n < 1:
        raise ValueError("n doit être un entier strictement positif.")
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def chiffrer(m: int, e: int, n: int) -> int:
    if not 0 <= m < n:
        raise ValueError(f"Le message {m} doit être compris entre 0 et n - 1 = {n - 1}.")
    return puissance_mod(m, e, n)


def dechiffrer(c: int, d: int, n: int) -> int:
    return puissance_mod(c, d, n)


# ---------------------------------------------------------------------------
# 3) Mots : une lettre = un nombre (A = 0 ... Z = 25)
# ---------------------------------------------------------------------------
def chiffrer_mot(mot: str, e: int, n: int) -> list:
    if n <= 25:
        raise ValueError("Il faut n > 25 pour chiffrer des lettres.")
    return [chiffrer(indice(c), e, n) for c in normaliser(mot)]


def dechiffrer_mot(nombres, d: int, n: int) -> str:
    resultat = []
    for c in nombres:
        m = dechiffrer(c, d, n)
        if not 0 <= m <= 25:
            raise ValueError(
                f"Le nombre {c} donne {m} : ce n'est pas une lettre (0 à 25). "
                f"La clé est-elle la bonne ?")
        resultat.append(lettre(m))
    return "".join(resultat)


def lire_nombres(texte: str) -> list:
    """'849 1315, 873' -> [849, 1315, 873]  (séparateurs : espaces, virgules, retours à la ligne)."""
    morceaux = texte.replace(",", " ").replace(";", " ").split()
    try:
        return [int(m) for m in morceaux]
    except ValueError:
        raise ValueError("Saisissez des nombres entiers séparés par des espaces.")


# ---------------------------------------------------------------------------
# 4) Casser une clé publique en factorisant n
# ---------------------------------------------------------------------------
def factoriser(n: int):
    """Essaie les diviseurs 2, 3, 4... et retourne (p, q) avec p * q = n."""
    i = 2
    while i * i <= n:
        if n % i == 0:
            return i, n // i
        i += 1
    raise ValueError(f"n = {n} est premier : impossible de le factoriser en p × q.")


def casser(n: int, e: int) -> Cles:
    """À partir de la clé publique (n, e) : retrouve p et q, puis φ et d."""
    p, q = factoriser(n)
    phi = (p - 1) * (q - 1)
    if not verifier_e(e, phi):
        raise ValueError(f"e = {e} n'est pas valide pour φ = {phi} : la clé publique est incohérente.")
    return Cles(p, q, n, phi, e, trouver_d(e, phi))
