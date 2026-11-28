# CryptoBox

Outil de chiffrements classiques, développé dans le cadre du TP *Biométrie et sécurisation des données*.

| Séance | Contenu |
|---|---|
| TP1 | César (avec force brute), substitution, transposition par colonnes |
| TP2 | Vigenère (chiffrement, déchiffrement) et casseur automatique de Vigenère |

Tous les algorithmes sont codés à la main : **aucune bibliothèque de cryptographie**, uniquement la bibliothèque standard de Python.

## Lancer l'outil

Il faut Python 3.8 ou plus. L'interface utilise Tkinter, fourni avec Python (sous Linux : `sudo apt install python3-tk`).

- **Windows** : double-clic sur `lancer.bat` (ou sur `lancer.py`).
- **Tous systèmes** : dans un terminal ouvert dans ce dossier, `python lancer.py` (ou `python3 lancer.py`).

L'interface a un onglet par chiffrement : **César**, **Substitution**, **Transposition par colonnes**, **Vigenère**.
Le bouton « Résultat → entrée » permet d'enchaîner plusieurs opérations (par exemple retirer plusieurs couches de chiffrement).

Utilisation en code :

```python
from cryptobox import cesar, substitution, transposition, vigenere

cesar.chiffrer("BONJOUR", 3)                       # 'ERQMRXU'
vigenere.chiffrer("ATTAQUE A L'AUBE", "CLE")       # "CEXCBYG L P'CFFG"
cle = vigenere.casser(texte_chiffre, 7)            # clé retrouvée, longueur 7 connue
vigenere.casser_longueur_inconnue(texte_chiffre)   # essaie L = 2 à 10
```

## Comment fonctionnent les algorithmes

### Conventions

- **César, substitution, transposition** : le message est converti en majuscules A–Z (sans espaces, accents, chiffres ni ponctuation) par `utils.normaliser`.
- **Vigenère** : le message est mis en majuscules sans accents (`utils.majuscules_sans_accents`), mais les espaces, chiffres et ponctuation sont **recopiés tels quels**. La clé n'avance que sur les lettres.

On note A = 0, B = 1, ..., Z = 25 (fonctions `utils.indice` et `utils.lettre`).

### César (`cesar.py`)

Chaque lettre est décalée de `k` : `C = (M + k) mod 26`. Le déchiffrement décale de `-k`.
La **force brute** essaie les 25 clés (k = 1 à 25) et ne garde que la plus plausible. Comme le message n'a pas d'espaces, on ne cherche pas de mots : `langue.py` calcule un score en combinant la fréquence des lettres et la proportion de bigrammes courants (`ES`, `LE`, `EN`...). Si le message est trop court pour trancher, l'outil prévient.

### Substitution (`substitution.py`)

La clé est une permutation des 26 lettres : A devient la 1re lettre de la clé, B la 2e, etc. Pour déchiffrer, on construit la clé inverse (la lettre de rang `i` de la clé redevient la `i`-ième lettre de l'alphabet). `generer_cle` produit une clé aléatoire avec un mélange de Fisher-Yates écrit à la main, sans lettre qui reste à sa place.

### Transposition par colonnes (`transposition.py`)

Le message est écrit en lignes sous le mot-clé (dernière ligne complétée par des `X`). Les colonnes sont numérotées dans l'ordre alphabétique des lettres du mot-clé (à lettre égale, la colonne de gauche d'abord), puis lues de haut en bas dans cet ordre. Au déchiffrement, on découpe le message chiffré en colonnes de même hauteur, on les remet à leur place d'origine et on relit ligne par ligne. Les `X` de remplissage restent en fin de message.

### Vigenère (`vigenere.py`)

C'est un César dont le décalage change à chaque lettre : la lettre n° `i` du texte est décalée de la lettre n° `i mod |clé|` de la clé. `C = (M + K) mod 26`, et `M = (C - K) mod 26` pour déchiffrer. Un compteur de position n'avance que lorsqu'on rencontre une lettre : un espace, une virgule ou un chiffre ne consomme pas de lettre de clé.

Exemples de l'énoncé, vérifiés par les tests :

| Clé | Clair | Chiffré |
|---|---|---|
| `CLE` | `ATTAQUE A L'AUBE` | `CEXCBYG L P'CFFG` |
| `TP` | `LA CLE, 14H` | `EP VAX, 14W` |

### Casseur de Vigenère (`vigenere.casser`)

Idée : si la clé fait `L` lettres, les lettres n° 1, 1+L, 1+2L... ont toutes été décalées de la **même** lettre de clé. Chaque colonne est donc un simple César, que l'on casse par analyse de fréquences.

1. Garder seulement les lettres du texte chiffré.
2. Les répartir en `L` colonnes (`decouper_colonnes`).
3. Dans chaque colonne, trouver la lettre la plus fréquente : en français, c'est un **E** chiffré (`lettre_la_plus_frequente`).
4. Décalage = (lettre - E) mod 26 ; la lettre de clé est la lettre de ce rang.
5. Assembler les `L` lettres : c'est la clé. `casser_et_dechiffrer` déchiffre ensuite le texte et vérifie qu'il est lisible.

Pour le **bonus (longueur inconnue)**, `casser_longueur_inconnue` essaie L = 2 à 10, mesure la lisibilité du texte obtenu avec le même score que la force brute de César, puis garde la plus petite longueur dont le résultat est lisible. (Un multiple de la bonne longueur marche aussi, d'où le choix de la plus petite.)
La méthode demande un texte français assez long : environ 60 lettres par colonne ou plus.

## Tests

```bash
python -m unittest discover -v
```

Les tests vérifient les exemples de l'énoncé de chaque séance, les allers-retours chiffrement/déchiffrement, la force brute de César, et le casseur de Vigenère sur un texte français écrit pour les tests (longueur de clé connue et inconnue).

## Structure du dépôt

```
├── lancer.py             double-clic pour lancer l'application
├── lancer.bat            idem sous Windows
├── cryptobox/
│   ├── utils.py          normalisation des textes (table d'accents écrite à la main)
│   ├── cesar.py          César + force brute
│   ├── substitution.py   génération de clé, chiffrement, déchiffrement
│   ├── transposition.py  transposition par colonnes + affichage du tableau
│   ├── vigenere.py       Vigenère + casseur
│   ├── langue.py         score statistique d'une langue (lisibilité)
│   ├── gui.py            interface Tkinter (un onglet par chiffrement)
│   └── __main__.py       python -m cryptobox
└── tests/
    ├── test_classiques.py
    └── test_vigenere.py
```

Pour ajouter un chiffrement : créer `cryptobox/<nom>.py` avec `chiffrer` / `dechiffrer`, ajouter ses tests dans `tests/`, puis un onglet dans `gui.py`.

## Captures d'écran

<!-- Ajouter ici vos captures : créer un dossier docs/, y mettre les images, puis
     ![Onglet Vigenère](docs/vigenere.png) -->

## Équipe

- MELZI Salim
- BENYAHIA Yanis Abdelmadjid
