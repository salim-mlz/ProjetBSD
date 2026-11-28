import unittest

from cryptobox import vigenere
from cryptobox.utils import majuscules_sans_accents

# Texte français écrit pour les tests (pas assez court : le casseur a besoin de statistiques)
TEXTE_FR = """La biométrie consiste à identifier une personne grâce à ses caractéristiques
physiques ou comportementales. L'empreinte digitale, le visage, l'iris et la voix sont les
exemples les plus connus. Contrairement à un mot de passe, une donnée biométrique ne peut pas
être changée en cas de fuite, ce qui rend sa protection particulièrement importante. Les
entreprises qui collectent ces informations doivent donc les chiffrer avant de les stocker, et
limiter strictement les personnes autorisées à les consulter. Les méthodes de chiffrement
classiques, comme celle de César ou celle de Vigenère, ne protègent plus aucun secret
aujourd'hui, mais elles permettent de comprendre les principes de base : une clé, un message
clair, un message chiffré et un algorithme public. Un bon système de sécurité ne repose jamais
sur le secret de l'algorithme. Il repose uniquement sur le secret de la clé, que l'on doit
choisir longue, aléatoire et que l'on doit renouveler régulièrement. Enfin, il ne faut pas
oublier que la meilleure technique de chiffrement reste inutile si les utilisateurs notent
leurs clés sur un papier collé sous leur clavier. Dans une entreprise bien organisée, chaque
employé reçoit une formation régulière, et les accès sont contrôlés par plusieurs moyens
complémentaires : badge, code personnel, et parfois vérification de l'empreinte digitale."""


class TestConventions(unittest.TestCase):
    def test_majuscules_sans_accents(self):
        self.assertEqual(majuscules_sans_accents("Clé à l'école"), "CLE A L'ECOLE")
        self.assertEqual(majuscules_sans_accents("Œuvre n°1 : ça va ?"), "OEUVRE N°1 : CA VA ?")


class TestVigenere(unittest.TestCase):
    def test_exemples_enonce(self):
        self.assertEqual(vigenere.chiffrer("ATTAQUE A L'AUBE", "CLE"), "CEXCBYG L P'CFFG")
        self.assertEqual(vigenere.chiffrer("LA CLE, 14H", "TP"), "EP VAX, 14W")

    def test_dechiffrement_exemples(self):
        self.assertEqual(vigenere.dechiffrer("CEXCBYG L P'CFFG", "CLE"), "ATTAQUE A L'AUBE")
        self.assertEqual(vigenere.dechiffrer("EP VAX, 14W", "TP"), "LA CLE, 14H")

    def test_cle_n_avance_que_sur_les_lettres(self):
        # Avec la clé "AB", si la ponctuation consommait une lettre de clé, ce résultat changerait
        self.assertEqual(vigenere.chiffrer("AAA", "AB"), "ABA")
        self.assertEqual(vigenere.chiffrer("A, A 1 A", "AB"), "A, B 1 A")

    def test_accents_et_casse(self):
        self.assertEqual(vigenere.chiffrer("Clé à l'école", "A"), "CLE A L'ECOLE")
        self.assertEqual(vigenere.chiffrer("été", "b"), vigenere.chiffrer("ETE", "B"))

    def test_aller_retour(self):
        for cle in ["A", "CLE", "SXYDIJIF", "Zèbre"]:
            chiffre = vigenere.chiffrer(TEXTE_FR, cle)
            self.assertEqual(vigenere.dechiffrer(chiffre, cle), majuscules_sans_accents(TEXTE_FR))

    def test_cle_invalide(self):
        for mauvaise in ["", "123", " !"]:
            with self.assertRaises(ValueError):
                vigenere.chiffrer("ABC", mauvaise)


class TestCasseur(unittest.TestCase):
    def test_casse_plusieurs_cles(self):
        for cle in ["KEY", "LUNE", "SOLEIL", "MARRONS"]:
            chiffre = vigenere.chiffrer(TEXTE_FR, cle)
            self.assertEqual(vigenere.casser(chiffre, len(cle)), cle, cle)

    def test_ignore_ponctuation_et_espaces(self):
        chiffre = vigenere.chiffrer(TEXTE_FR, "SOLEIL")
        self.assertEqual(vigenere.casser(chiffre.replace(" ", "\n"), 6), "SOLEIL")

    def test_casser_et_dechiffrer_lisible(self):
        res = vigenere.casser_et_dechiffrer(vigenere.chiffrer(TEXTE_FR, "SOLEIL"), 6)
        self.assertEqual(res.cle, "SOLEIL")
        self.assertTrue(res.lisible)
        self.assertTrue(res.clair.startswith("LA BIOMETRIE CONSISTE"))

    def test_mauvaise_longueur_pas_lisible(self):
        res = vigenere.casser_et_dechiffrer(vigenere.chiffrer(TEXTE_FR, "SOLEIL"), 4)
        self.assertFalse(res.lisible)

    def test_longueur_inconnue(self):
        for cle in ["KEY", "LUNE", "SOLEIL", "MARRONS"]:
            res = vigenere.casser_longueur_inconnue(vigenere.chiffrer(TEXTE_FR, cle))
            self.assertEqual((res.longueur, res.cle), (len(cle), cle), cle)

    def test_erreurs(self):
        with self.assertRaises(ValueError):
            vigenere.casser("ABC", 10)
        with self.assertRaises(ValueError):
            vigenere.casser("ABCDEF", 0)


if __name__ == "__main__":
    unittest.main()
