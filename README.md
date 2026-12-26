# CryptoBox

Outil de chiffrements classiques, développé dans le cadre du TP *Biométrie et sécurisation des données*.

| Séance | Contenu |
|---|---|
| TP1 | César (avec force brute), substitution, transposition par colonnes |
| TP2 | Vigenère (chiffrement, déchiffrement) et casseur automatique de Vigenère |
| TP3 | RSA jouet (clés, chiffrement, déchiffrement, casse par factorisation) et empreintes SHA-256 |
| TP4 | Enquête : retrouver à qui appartient une trace de doigt (comparaison d'images), puis déchiffrer un message Vigenère |

Les algorithmes de chiffrement sont codés à la main : **aucune bibliothèque de cryptographie** (pas de `pow(m, e, n)` pour RSA non plus). Exceptions voulues par les TP : les empreintes SHA-256 utilisent `hashlib` (TP3, bibliothèque standard de Python) et la comparaison d'images de l'enquête utilise OpenCV (TP4).

## Lancer l'outil

Il faut Python 3.8 ou plus. L'interface utilise Tkinter, fourni avec Python (sous Linux : `sudo apt install python3-tk`).

- **Windows** : double-clic sur `lancer.bat` (ou sur `lancer.py`).
- **Tous systèmes** : dans un terminal ouvert dans ce dossier, `python lancer.py` (ou `python3 lancer.py`).

L'interface a un onglet par module : **César**, **Substitution**, **Transposition par colonnes**, **Vigenère**, **RSA jouet**, **SHA-256**.
Le bouton « Résultat → entrée » permet d'enchaîner plusieurs opérations (par exemple retirer plusieurs couches de chiffrement).

Utilisation en code :

```python
from cryptobox import cesar, substitution, transposition, vigenere, rsa, empreintes

cesar.chiffrer("BONJOUR", 3)                       # 'ERQMRXU'
rsa.chiffrer_mot("BSD", 3, 55)                     # [1, 2, 27]
empreintes.sha256_texte("abc")                     # 'ba7816bf...'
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

### RSA jouet (`rsa.py`)

RSA repose sur une clé publique `(n, e)` pour chiffrer et une clé privée `(n, d)` pour déchiffrer. Ici les nombres sont tout petits : c'est un modèle pour comprendre, pas un chiffrement sûr.

**Fabriquer les clés** (`calculer_cles`) à partir de deux nombres premiers `p` et `q` et d'un exposant `e` :
1. `n = p × q` et `φ = (p − 1) × (q − 1)`. On exige `n > 25` pour pouvoir chiffrer les 26 lettres.
2. `verifier_e` : `e` est valide si aucun nombre de 2 à `e` ne divise à la fois `e` et `φ` (donc `e` et `φ` n'ont aucun diviseur commun).
3. `trouver_d` : on essaie `d = 1, 2, 3...` jusqu'à `(e × d) mod φ = 1`.

**Puissance modulaire** (`puissance_mod`) : sans `pow(m, e, n)`, on part de `r = 1`, puis on répète `e` fois `r = (r × m) mod n`. On réduit modulo `n` à chaque étape pour que les nombres restent petits.

**Chiffrer / déchiffrer** : `c = puissance_mod(m, e, n)` et `m = puissance_mod(c, d, n)`. Pour un mot, A = 0, ..., Z = 25 et chaque lettre est chiffrée seule : un mot de 8 lettres donne 8 nombres (`chiffrer_mot` / `dechiffrer_mot`). Si un nombre déchiffré n'est pas compris entre 0 et 25, l'outil signale que la clé est sans doute fausse.

**Casser une clé publique** (`casser`) : la sécurité de RSA vient de la difficulté de retrouver `p` et `q` à partir de `n`. Avec un petit `n`, on essaie les diviseurs 2, 3, 4... jusqu'à trouver `p` (`factoriser`), puis `q = n / p`, on recalcule `φ` et `d`, et on déchiffre. C'est exactement pourquoi on utilise de très grands nombres en pratique.

| Entrée | Résultat |
|---|---|
| `p = 5, q = 11, e = 3` | `n = 55, φ = 40, d = 27` |
| chiffrer `9` / déchiffrer `14` | `14` / `9` |
| chiffrer `BSD` | `1 2 27` |
| `p = 61, q = 53, e = 17` | `n = 3233, d = 2753` ; chiffrer `65` donne `2790` |

### Empreintes SHA-256 (`empreintes.py`)

Une fonction de hachage transforme n'importe quelles données en une empreinte de 64 caractères hexadécimaux ; la moindre modification des données change complètement l'empreinte, et on ne peut pas retrouver les données à partir de l'empreinte. On utilise `hashlib` de la bibliothèque standard.

- `sha256_texte(texte)` : empreinte d'un texte (encodé en UTF-8, utilisé tel quel).
- `sha256_fichier(chemin)` : empreinte d'un fichier, lu par blocs de 64 Ko pour que les gros fichiers n'encombrent pas la mémoire.
- `comparer_fichiers(a, b)` : deux fichiers sont identiques si et seulement si leurs empreintes sont égales.
- `casser_mot_de_passe(empreinte, 4)` : retrouve un mot de passe court par **force brute**. On teste AAAA, AAAB, ..., ZZZZ (26⁴ = 456 976 possibilités), on calcule l'empreinte de chacun et on garde celui qui a la même empreinte. Cela montre pourquoi un mot de passe court n'est pas protégé par le hachage.

| Texte | SHA-256 |
|---|---|
| `abc` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` |
| (vide) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `BSD` | `49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93` |

## Enquête : à qui appartient la trace ? (TP4)

Un message est chiffré avec Vigenère ; sa clé est celle du coupable, c'est-à-dire la personne dont l'empreinte correspond à la trace de doigt relevée sur la clé USB. Il faut donc d'abord retrouver le coupable (comparaison d'images), puis déchiffrer.

### Lancer

```bash
pip install -r requirements.txt        # OpenCV (l'enquête est le seul module qui en a besoin)
python -m cryptobox.enquete enquete/trace.png enquete/empreintes --message enquete/message.txt --annoter docs/coupable_annote.png --montage docs/comparaison_top3.png
```

- `enquete/trace.png` et `enquete/message.txt` sont dans le dépôt.
- `enquete/empreintes/` doit contenir une image par suspect (les empreintes reçues sur Discord, non versionnées). Le nom du fichier donne la team et la clé : `team25_FRAMBOISE.png`, ou simplement `ACACIA.png` quand on ne connaît pas le numéro de team. Seule la clé compte pour le déchiffrement.
- Sans `--message`, le programme affiche seulement le tableau des scores et le coupable.

### Comment ça marche (`enquete.py`)

1. `charger_suspects` lit les images (en niveaux de gris, comme demandé) et déduit la team et la clé du nom de fichier.
2. `score(trace, empreinte)` est le programme de score de l'énoncé : les deux images sont réduites de moitié ; la trace est tournée de -60° à +60° (pas de 3°) ; on garde son **centre** (le fond gris autour fausserait le score) et on le fait glisser sur l'empreinte (`cv2.matchTemplate`, corrélation normalisée). Le score est la meilleure corrélation trouvée, entre -1 et 1. `localiser` fait le même calcul mais retourne aussi l'angle et la position, pour pouvoir annoter l'image.
3. `comparer` calcule le score de chaque suspect et trie du plus haut au plus bas.
4. `trouver_coupable` : si le meilleur score dépasse le **seuil de 0,60**, c'est le coupable ; sinon personne n'a ce doigt et la réponse est `INCONNU`.
5. `enqueter` déchiffre le message avec la clé du coupable (`vigenere.dechiffrer`, le module du TP2) et `extraire_code` lit le mot qui suit « LE CODE EST ».

### Tous nos scores (49 empreintes, seuil 0,60)

Le numéro de team vient du bandeau « Team N » écrit en bas de chaque image. Nous avons fait deux échanges avec les autres teams : le second a ajouté 6 empreintes (CITRON, CYPRES, HETRE, PLATANE, TILLEUL, TULIPE), dont les scores sont entre 0,27 et 0,44 et ne changent pas le résultat.

Ce bandeau fait partie de l'image comparée, mais il ne fausse pas le calcul : nous avons recalculé tous les scores en le retirant, l'écart maximal est de 0,017 (VANILLE, 0,375) et le classement est identique (ACACIA reste à 0,8165).

| Rang | Team | Clé | Score | > seuil |
|---|---|---|---|---|
| 1 | 43 | ACACIA | 0.8165 | **oui** |
| 2 | 37 | CHENE | 0.5401 | non |
| 3 | 42 | SEQUOIA | 0.5072 | non |
| 4 | 10 | LAVANDE | 0.4824 | non |
| 5 | 52 | ANIS | 0.4784 | non |
| 6 | 46 | FUSAIN | 0.4688 | non |
| 7 | 15 | MUSCADE | 0.4684 | non |
| 8 | 3 | TAMARIN | 0.4629 | non |
| 9 | 38 | ERABLE | 0.4623 | non |
| 10 | 35 | ORCHIDEE | 0.4605 | non |
| 11 | 34 | GLYCINE | 0.4525 | non |
| 12 | 21 | AMANDE | 0.4464 | non |
| 13 | 30 | JASMIN | 0.4449 | non |
| 14 | 50 | CORIANDRE | 0.4418 | non |
| 15 | 1 | CITRON | 0.4371 | non |
| 16 | 44 | EBENE | 0.4336 | non |
| 17 | 25 | FRAMBOISE | 0.4323 | non |
| 18 | 2 | SAFRAN | 0.4248 | non |
| 19 | 24 | NOYER | 0.4242 | non |
| 20 | 18 | BASILIC | 0.4167 | non |
| 21 | 29 | LILAS | 0.4163 | non |
| 22 | 5 | MENTHE | 0.4160 | non |
| 23 | 11 | FIGUIER | 0.4145 | non |
| 24 | 47 | HETRE | 0.4083 | non |
| 25 | 36 | SAPIN | 0.4067 | non |
| 26 | 20 | POIVRIER | 0.4012 | non |
| 27 | 39 | BOULEAU | 0.3954 | non |
| 28 | 23 | CERISIER | 0.3872 | non |
| 29 | 41 | CYPRES | 0.3854 | non |
| 30 | 33 | TULIPE | 0.3765 | non |
| 31 | 14 | VANILLE | 0.3750 | non |
| 32 | 8 | PLATANE | 0.3677 | non |
| 33 | 22 | PECHER | 0.3635 | non |
| 34 | 32 | PIVOINE | 0.3463 | non |
| 35 | 17 | ROMARIN | 0.3454 | non |
| 36 | 13 | GINGEMBRE | 0.3441 | non |
| 37 | 28 | BAMBOU | 0.3361 | non |
| 38 | 51 | CUMIN | 0.3277 | non |
| 39 | 31 | MIMOSA | 0.3166 | non |
| 40 | 45 | MELEZE | 0.3131 | non |
| 41 | 26 | MYRTILLE | 0.3114 | non |
| 42 | 49 | PIMENT | 0.3029 | non |
| 43 | 19 | ORANGER | 0.2916 | non |
| 44 | 40 | PEUPLIER | 0.2801 | non |
| 45 | 7 | NOISETTE | 0.2763 | non |
| 46 | 4 | OLIVIER | 0.2706 | non |
| 47 | 48 | TILLEUL | 0.2652 | non |
| 48 | 27 | COTON | 0.2566 | non |
| 49 | 9 | CANNELLE | 0.2165 | non |

Un seul score dépasse le seuil : **ACACIA (team 43), 0,8165**. L'écart avec le suivant (CHENE, 0,5401) est de 0,27 point. Déchiffré avec la clé ACACIA, le message commence par « FAUX POSITIF : VOUS CROYIEZ AVOIR LE SUJET. VRAI NEGATIF : VOUS NE L'AVEZ PAS. » et se termine par « LE CODE EST ... » (le code est saisi sur la plateforme). Avec les clés de nos autres suspects, par exemple TAMARIN, le texte reste illisible.

### Le piège rencontré : le faux jumeau

Les empreintes qui ressemblent le plus à la trace sans être la bonne sont **CHENE** (team 37, 0,54) et **SEQUOIA** (team 42, 0,50) ; CHENE est même dans notre carnet. À l'œil, leurs sillons ont la même allure que ceux de la trace (lignes courbes parallèles), et on pourrait croire à une bonne piste. Le montage ci-dessous compare la trace (à gauche, remise à l'orientation trouvée) à la zone la plus ressemblante de chaque empreinte (à droite) :

![Trace comparée aux trois meilleurs scores](docs/comparaison_top3.png)

Pour ACACIA, les sillons ont les mêmes courbures et les mêmes détails (petites bifurcations) aux mêmes endroits. Pour CHENE et SEQUOIA, le meilleur appariement tombe au bord de l'empreinte, sur une zone qui ne ressemble qu'approximativement. Leurs scores restent sous 0,60. Il ne faut donc pas s'arrêter à « ça ressemble » : c'est le score et le seuil qui décident, et on garde toujours le score le plus haut.

Si aucun score n'avait dépassé 0,60 (cas du « faux doigt »), la réponse aurait été `INCONNU`. Le programme gère ce cas (voir `tests/test_enquete.py`), mais ce n'est pas le nôtre.

### Où la trace a été prise (bonus)

Empreinte du coupable (ACACIA) : le **rectangle rouge** est la zone comparée (le centre de la trace), le **contour orange** est la trace entière, remise à l'orientation de l'empreinte (rotation de -33°). La trace vient donc de la partie centrale du doigt, autour de la boucle des sillons, un peu à gauche du milieu.

![Empreinte du coupable annotée](docs/coupable_annote.png)

## Tests

```bash
python -m unittest discover -v
```

Les tests vérifient les exemples de l'énoncé de chaque séance, les allers-retours chiffrement/déchiffrement, la force brute de César, le casseur de Vigenère sur un texte français écrit pour les tests (longueur de clé connue et inconnue), la `puissance_mod` de RSA comparée à `pow` (seulement dans le test), la casse d'une clé RSA, et les empreintes de textes et de fichiers.

## Structure du dépôt

```
├── lancer.py             double-clic pour lancer l'application
├── lancer.bat            idem sous Windows
├── requirements.txt      OpenCV (pour l'enquête uniquement)
├── enquete/              trace.png et message.txt ; y placer le dossier empreintes/
├── docs/                 images du README (empreinte annotée, montage des scores)
├── cryptobox/
│   ├── utils.py          normalisation des textes (table d'accents écrite à la main)
│   ├── cesar.py          César + force brute
│   ├── substitution.py   génération de clé, chiffrement, déchiffrement
│   ├── transposition.py  transposition par colonnes + affichage du tableau
│   ├── vigenere.py       Vigenère + casseur
│   ├── rsa.py            RSA jouet : clés, puissance_mod, chiffrement, casse
│   ├── empreintes.py     SHA-256 : texte, fichier, comparaison, mot de passe
│   ├── enquete.py        enquête : scores trace/empreintes (OpenCV), coupable, déchiffrement
│   ├── langue.py         score statistique d'une langue (lisibilité)
│   ├── gui.py            interface Tkinter (un onglet par chiffrement)
│   └── __main__.py       python -m cryptobox
└── tests/
    ├── test_classiques.py
    ├── test_vigenere.py
    ├── test_rsa_sha.py
    └── test_enquete.py
```

Pour ajouter un chiffrement : créer `cryptobox/<nom>.py` avec `chiffrer` / `dechiffrer`, ajouter ses tests dans `tests/`, puis un onglet dans `gui.py`.


## Équipe

- MELZI Salim
- BENYAHIA Yanis Abdelmadjid
