# CryptoBox

Outil de chiffrements classiques, développé dans le cadre du TP *Biométrie et sécurisation des données*.

**Brique 1** : César (avec force brute), substitution, transposition par colonnes.
Tous les algorithmes sont codés à la main : aucune bibliothèque de cryptographie, uniquement la bibliothèque standard de Python.

## Lancer l'application

Python 3.8 ou plus. Tkinter est fourni avec Python (sous Linux : `sudo apt install python3-tk`).

- **Windows** : double-clic sur `lancer.bat` (ou sur `lancer.py`).
- **Tous systèmes** : dans un terminal ouvert dans ce dossier, `python lancer.py` (ou `python3 lancer.py`).

L'interface a un onglet par chiffrement. Le bouton « Résultat → entrée » permet d'enchaîner plusieurs couches (par exemple déchiffrer la transposition, puis la substitution, puis le César).

## Conventions

- Les messages sont convertis en **majuscules A–Z** : pas d'espaces, d'accents, de chiffres ni de ponctuation.
- **César** : `C = (M + k) mod 26`. La force brute teste les 25 clés (k = 1 à 25) et ne retourne que la plus plausible, d'après les fréquences des lettres et des bigrammes (français, anglais ou automatique). Si le message est trop court pour trancher, l'outil le signale.
- **Substitution** : la clé est un alphabet de 26 lettres. A est remplacé par la 1re lettre de la clé, B par la 2e, etc.
- **Transposition** : le message est écrit en lignes sous le mot-clé (dernière ligne complétée par des `X`). Les colonnes sont numérotées dans l'ordre alphabétique des lettres du mot-clé (à lettre égale, la colonne de gauche d'abord), puis lues de haut en bas dans cet ordre. Au déchiffrement, les `X` de remplissage restent en fin de message.

## Exemples de référence (vérifiés par les tests)

| Chiffrement | Clé | Clair | Chiffré |
|---|---|---|---|
| César | k = 3 | `BONJOUR` | `ERQMRXU` |
| Substitution | `QWERTYUIOPASDFGHJKLZXCVBNM` | `ATTAQUE` | `QZZQJXT` |
| Transposition | `PORTE` | `RENDEZVOUSAMIDI` | `ESIEVMRZANOIDUD` |

## Utilisation en code

```python
from cryptobox import cesar, substitution, transposition

cesar.chiffrer("BONJOUR", 3)                      # 'ERQMRXU'
cesar.force_brute("ERQMRXU")                      # (cle, clair, fiable)
cle = substitution.generer_cle()
substitution.dechiffrer(substitution.chiffrer("ATTAQUE", cle), cle)   # 'ATTAQUE'
transposition.chiffrer("RENDEZVOUSAMIDI", "PORTE")                    # 'ESIEVMRZANOIDUD'
```

## Tests

```bash
python -m unittest discover -v
```

## Structure du dépôt

```
cryptobox/
├── lancer.py             double-clic pour lancer l'application
├── lancer.bat            idem sous Windows
├── cryptobox/
│   ├── utils.py          normalisation A-Z (table d'accents écrite à la main)
│   ├── cesar.py          César + force brute
│   ├── substitution.py   génération de clé, chiffrement, déchiffrement
│   ├── transposition.py  transposition par colonnes + affichage du tableau
│   ├── langue.py         score statistique d'une langue (pour la force brute)
│   ├── gui.py            interface Tkinter
│   └── __main__.py       point d'entrée : python -m cryptobox
└── tests/
    └── test_classiques.py
```

Pour ajouter un chiffrement aux prochaines séances : créer `cryptobox/<nom>.py` avec `chiffrer` / `dechiffrer`, ajouter ses tests dans `tests/`, puis un onglet dans `gui.py`.

## Équipe

- Nom 1
- Nom 2
