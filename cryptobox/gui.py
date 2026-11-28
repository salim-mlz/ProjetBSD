"""Interface graphique (Tkinter) de CryptoBox.

Lancer :  python -m cryptobox      (Tkinter est fourni avec Python ;
sous Linux : sudo apt install python3-tk)
"""

import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from . import cesar, substitution, transposition, vigenere
from .utils import ALPHABET, majuscules_sans_accents, normaliser

POLICE_TEXTE = ("Consolas", 11)
POLICE_CLE = ("Consolas", 12)

LANGUES = {"Français": "fr", "Anglais": "en", "Auto": "auto"}


class OngletBase(ttk.Frame):
    """Squelette commun : entrée, paramètres, boutons, sortie, barre d'état."""

    TEXTE_ENTREE = "Message d'entrée (converti en majuscules A–Z, sans espaces ni accents)"

    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.columnconfigure(0, weight=1)

        ttk.Label(self, text=self.TEXTE_ENTREE).grid(row=0, column=0, sticky="w")
        self.entree = scrolledtext.ScrolledText(self, height=7, wrap="word", font=POLICE_TEXTE)
        self.entree.grid(row=1, column=0, sticky="nsew", pady=(2, 8))

        self.zone_params = ttk.LabelFrame(self, text="Paramètres", padding=8)
        self.zone_params.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        self.zone_boutons = ttk.Frame(self)
        self.zone_boutons.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        ttk.Label(self, text="Résultat").grid(row=4, column=0, sticky="w")
        self.sortie = scrolledtext.ScrolledText(self, height=7, wrap="word", font=POLICE_TEXTE)
        self.sortie.grid(row=5, column=0, sticky="nsew", pady=(2, 8))

        self.rowconfigure(1, weight=1)
        self.rowconfigure(5, weight=1)

        barre = ttk.Frame(self)
        barre.grid(row=6, column=0, sticky="ew")
        barre.columnconfigure(0, weight=1)
        self.statut = ttk.Label(barre, text="")
        self.statut.grid(row=0, column=0, sticky="w")
        ttk.Button(barre, text="Copier le résultat", command=self.copier).grid(row=0, column=1, padx=4)
        ttk.Button(barre, text="Résultat → entrée", command=self.reinjecter).grid(row=0, column=2, padx=4)
        ttk.Button(barre, text="Effacer", command=self.effacer).grid(row=0, column=3, padx=(4, 0))

        self.construire()

    def construire(self):
        raise NotImplementedError

    # Outils communs ---------------------------------------------------------
    def lire_message(self) -> str:
        """Message d'entrée normalisé (A–Z) ; erreur s'il ne contient aucune lettre."""
        message = normaliser(self.entree.get("1.0", "end-1c"))
        if not message:
            raise ValueError("Le message est vide : saisissez au moins une lettre A–Z.")
        return message

    def ecrire_sortie(self, texte: str):
        self.sortie.delete("1.0", "end")
        self.sortie.insert("1.0", texte)

    def info(self, message: str, erreur: bool = False):
        self.statut.config(text=message, foreground="#b00020" if erreur else "#2e7d32")

    def executer(self, action):
        """Exécute `action` et affiche proprement les erreurs de saisie."""
        try:
            action()
        except ValueError as e:
            self.info(str(e), erreur=True)
            messagebox.showerror("Saisie invalide", str(e))

    def ajouter_bouton(self, texte, commande):
        ttk.Button(self.zone_boutons, text=texte,
                   command=lambda: self.executer(commande)).pack(side="left", padx=(0, 8))

    def copier(self):
        self.clipboard_clear()
        self.clipboard_append(self.sortie.get("1.0", "end-1c"))
        self.info("Résultat copié dans le presse-papiers.")

    def reinjecter(self):
        texte = self.sortie.get("1.0", "end-1c")
        self.entree.delete("1.0", "end")
        self.entree.insert("1.0", texte)
        self.info("Le résultat a été placé dans la zone d'entrée.")

    def effacer(self):
        self.entree.delete("1.0", "end")
        self.sortie.delete("1.0", "end")
        self.info("")


class OngletCesar(OngletBase):
    def construire(self):
        self.k = tk.StringVar(value="3")
        ttk.Label(self.zone_params, text="Décalage k :").pack(side="left")
        ttk.Spinbox(self.zone_params, from_=0, to=25, width=5, textvariable=self.k,
                    wrap=True).pack(side="left", padx=8)

        ttk.Label(self.zone_params, text="Langue (force brute) :").pack(side="left", padx=(20, 0))
        self.langue = tk.StringVar(value="Français")
        ttk.Combobox(self.zone_params, textvariable=self.langue, values=list(LANGUES),
                     state="readonly", width=10).pack(side="left", padx=8)

        self.ajouter_bouton("Chiffrer", self.chiffrer)
        self.ajouter_bouton("Déchiffrer", self.dechiffrer)
        self.ajouter_bouton("Force brute", self.force_brute)

    def lire_k(self) -> int:
        try:
            return int(self.k.get())
        except ValueError:
            raise ValueError("Le décalage k doit être un entier.")

    def chiffrer(self):
        self.ecrire_sortie(cesar.chiffrer(self.lire_message(), self.lire_k()))
        self.info("Message chiffré.")

    def dechiffrer(self):
        self.ecrire_sortie(cesar.dechiffrer(self.lire_message(), self.lire_k()))
        self.info("Message déchiffré.")

    def force_brute(self):
        res = cesar.force_brute(self.lire_message(), LANGUES[self.langue.get()])
        self.k.set(str(res.cle))
        self.ecrire_sortie(res.clair)
        if res.fiable:
            self.info(f"Force brute : clé trouvée, k = {res.cle}.")
        else:
            self.info(f"Force brute : k = {res.cle} est le plus probable, mais le message "
                      f"est trop court ou ambigu pour en être sûr.", erreur=True)


class OngletSubstitution(OngletBase):
    def construire(self):
        ttk.Label(self.zone_params, text="Alphabet :").grid(row=0, column=0, sticky="w")
        ttk.Label(self.zone_params, text=ALPHABET, font=POLICE_CLE).grid(
            row=0, column=1, sticky="w", padx=8)

        ttk.Label(self.zone_params, text="Clé :").grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.cle = tk.StringVar()
        ttk.Entry(self.zone_params, textvariable=self.cle, font=POLICE_CLE, width=30).grid(
            row=1, column=1, sticky="w", padx=8, pady=(6, 0))
        ttk.Button(self.zone_params, text="Générer une clé", command=self.generer).grid(
            row=1, column=2, padx=4, pady=(6, 0))
        ttk.Button(self.zone_params, text="Copier la clé", command=self.copier_cle).grid(
            row=1, column=3, padx=4, pady=(6, 0))

        self.ajouter_bouton("Chiffrer", self.chiffrer)
        self.ajouter_bouton("Déchiffrer", self.dechiffrer)

    def generer(self):
        self.cle.set(substitution.generer_cle())
        self.info("Nouvelle clé générée : conservez-la pour pouvoir déchiffrer.")

    def copier_cle(self):
        self.clipboard_clear()
        self.clipboard_append(self.cle.get())
        self.info("Clé copiée dans le presse-papiers.")

    def cle_valide(self) -> str:
        if not self.cle.get().strip():
            raise ValueError("Générez ou saisissez d'abord une clé de 26 lettres.")
        cle = substitution.valider_cle(self.cle.get())
        self.cle.set(cle)
        return cle

    def chiffrer(self):
        self.ecrire_sortie(substitution.chiffrer(self.lire_message(), self.cle_valide()))
        self.info("Message chiffré.")

    def dechiffrer(self):
        self.ecrire_sortie(substitution.dechiffrer(self.lire_message(), self.cle_valide()))
        self.info("Message déchiffré.")


class OngletTransposition(OngletBase):
    def construire(self):
        self.motcle = tk.StringVar()
        ttk.Label(self.zone_params, text="Mot-clé :").pack(side="left")
        ttk.Entry(self.zone_params, textvariable=self.motcle, width=24,
                  font=POLICE_CLE).pack(side="left", padx=8)

        self.ajouter_bouton("Chiffrer", self.chiffrer)
        self.ajouter_bouton("Déchiffrer", self.dechiffrer)

        ttk.Label(self, text="Tableau de transposition (message clair, X de remplissage inclus)"
                  ).grid(row=7, column=0, sticky="w", pady=(8, 0))
        self.tableau = scrolledtext.ScrolledText(self, height=6, wrap="none", font=POLICE_TEXTE)
        self.tableau.grid(row=8, column=0, sticky="nsew", pady=(2, 0))
        self.rowconfigure(8, weight=1)

    def afficher_tableau(self, clair: str, motcle: str):
        self.tableau.config(state="normal")
        self.tableau.delete("1.0", "end")
        self.tableau.insert("1.0", transposition.tableau(clair, motcle))
        self.tableau.config(state="disabled")

    def chiffrer(self):
        clair, mot = self.lire_message(), self.motcle.get()
        self.ecrire_sortie(transposition.chiffrer(clair, mot))
        self.afficher_tableau(clair, mot)
        self.info("Message chiffré (la dernière ligne a été complétée par des X).")

    def dechiffrer(self):
        mot = self.motcle.get()
        clair = transposition.dechiffrer(self.lire_message(), mot)
        self.ecrire_sortie(clair)
        self.afficher_tableau(clair, mot)
        self.info("Message déchiffré (les X de fin sont du remplissage).")


class OngletVigenere(OngletBase):
    TEXTE_ENTREE = ("Message d'entrée (majuscules sans accents ; espaces, chiffres et "
                    "ponctuation conservés)")

    def construire(self):
        self.zone_params.columnconfigure(1, weight=1)
        self.cle = tk.StringVar()
        self.longueur = tk.StringVar(value="7")

        ttk.Label(self.zone_params, text="Clé :").grid(row=0, column=0, sticky="w")
        ttk.Entry(self.zone_params, textvariable=self.cle, font=POLICE_CLE, width=30).grid(
            row=0, column=1, sticky="w", padx=8)

        ttk.Label(self.zone_params, text="Longueur de la clé L (casseur) :").grid(
            row=1, column=0, sticky="w", pady=(6, 0))
        ttk.Spinbox(self.zone_params, from_=1, to=30, width=5, textvariable=self.longueur,
                    wrap=True).grid(row=1, column=1, sticky="w", padx=8, pady=(6, 0))

        self.ajouter_bouton("Chiffrer", self.chiffrer)
        self.ajouter_bouton("Déchiffrer", self.dechiffrer)
        self.ajouter_bouton("Casser (L connue)", self.casser)
        self.ajouter_bouton("Casser (L inconnue, 2 à 10)", self.casser_inconnue)

    def lire_message(self) -> str:
        """Ici la ponctuation est conservée : on ne passe pas par normaliser()."""
        message = majuscules_sans_accents(self.entree.get("1.0", "end-1c"))
        if not normaliser(message):
            raise ValueError("Le message est vide : saisissez au moins une lettre.")
        return message

    def lire_longueur(self) -> int:
        try:
            longueur = int(self.longueur.get())
        except ValueError:
            raise ValueError("La longueur L doit être un entier.")
        if longueur < 1:
            raise ValueError("La longueur L doit être au moins 1.")
        return longueur

    def chiffrer(self):
        self.ecrire_sortie(vigenere.chiffrer(self.lire_message(), self.cle.get()))
        self.info("Message chiffré.")

    def dechiffrer(self):
        self.ecrire_sortie(vigenere.dechiffrer(self.lire_message(), self.cle.get()))
        self.info("Message déchiffré.")

    def _afficher_resultat(self, res):
        self.cle.set(res.cle)
        self.longueur.set(str(res.longueur))
        self.ecrire_sortie(res.clair)
        if res.lisible:
            self.info(f"Casseur : clé trouvée = {res.cle} (longueur {res.longueur}).")
        else:
            self.info(f"Casseur : le texte obtenu avec la clé {res.cle} ne paraît pas lisible. "
                      f"Longueur incorrecte ou texte trop court ?", erreur=True)

    def casser(self):
        self._afficher_resultat(
            vigenere.casser_et_dechiffrer(self.lire_message(), self.lire_longueur()))

    def casser_inconnue(self):
        self._afficher_resultat(vigenere.casser_longueur_inconnue(self.lire_message()))


def main():
    racine = tk.Tk()
    racine.title("CryptoBox — brique 1 : chiffrements classiques")
    racine.geometry("880x740")
    racine.minsize(720, 620)

    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass

    onglets = ttk.Notebook(racine)
    onglets.pack(fill="both", expand=True, padx=6, pady=6)
    onglets.add(OngletCesar(onglets), text="César")
    onglets.add(OngletSubstitution(onglets), text="Substitution")
    onglets.add(OngletTransposition(onglets), text="Transposition par colonnes")
    onglets.add(OngletVigenere(onglets), text="Vigenère")

    racine.mainloop()
