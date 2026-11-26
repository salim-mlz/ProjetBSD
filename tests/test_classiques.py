import unittest

from cryptobox import cesar, substitution, transposition
from cryptobox.utils import ALPHABET, normaliser

CLE_QWERTY = "QWERTYUIOPASDFGHJKLZXCVBNM"

PHRASES_FR = [
    "LECHIFFREMENTDECESARESTUNDESPLUSANCIENSPROCEDESDECRYPTOGRAPHIECONNUS",
    "LASECURITEDESDONNEESBIOMETRIQUESESTUNEPRIORITEPOURLESENTREPRISES",
    "NOUSALLONSATTAQUERCEMESSAGEENTESTANTTOUTESLESCLESPOSSIBLES",
    "BONJOURCECIESTUNPETITMESSAGEDETESTPOURLAFORCEBRUTE",
]
PHRASES_EN = [
    "THECAESARCIPHERISONEOFTHEOLDESTKNOWNENCRYPTIONTECHNIQUESINHISTORY",
    "WEARETESTINGTHEBRUTEFORCEATTACKONAMESSAGEWRITTENINENGLISH",
]


class TestNormalisation(unittest.TestCase):
    def test_conventions(self):
        self.assertEqual(normaliser("Été, c'est l'œuvre n°1 !"), "ETECESTLOEUVREN")
        self.assertEqual(normaliser("  "), "")
        self.assertEqual(normaliser("Çà et là"), "CAETLA")


class TestExemplesEnonce(unittest.TestCase):
    def test_cesar(self):
        self.assertEqual(cesar.chiffrer("BONJOUR", 3), "ERQMRXU")
        self.assertEqual(cesar.dechiffrer("ERQMRXU", 3), "BONJOUR")

    def test_substitution(self):
        self.assertEqual(substitution.chiffrer("ATTAQUE", CLE_QWERTY), "QZZQJXT")
        self.assertEqual(substitution.dechiffrer("QZZQJXT", CLE_QWERTY), "ATTAQUE")

    def test_transposition(self):
        self.assertEqual(transposition.chiffrer("RENDEZVOUSAMIDI", "PORTE"), "ESIEVMRZANOIDUD")
        self.assertEqual(transposition.dechiffrer("ESIEVMRZANOIDUD", "PORTE"), "RENDEZVOUSAMIDI")


class TestCesar(unittest.TestCase):
    def test_aller_retour_toutes_les_cles(self):
        for p in PHRASES_FR:
            for k in range(26):
                self.assertEqual(cesar.dechiffrer(cesar.chiffrer(p, k), k), p)

    def test_cle_hors_intervalle(self):
        self.assertEqual(cesar.chiffrer("ABC", 29), cesar.chiffrer("ABC", 3))
        self.assertEqual(cesar.chiffrer("ABC", -1), "ZAB")

    def test_force_brute_francais(self):
        for p in PHRASES_FR:
            for k in range(1, 26):
                res = cesar.force_brute(cesar.chiffrer(p, k), "fr")
                self.assertEqual((res.cle, res.clair), (k, p), f"k={k} {p}")
                self.assertTrue(res.fiable)

    def test_force_brute_anglais_et_auto(self):
        for p in PHRASES_EN:
            for k in range(1, 26):
                for langue in ("en", "auto"):
                    res = cesar.force_brute(cesar.chiffrer(p, k), langue)
                    self.assertEqual((res.cle, res.clair), (k, p), f"{langue} k={k}")
        for p in PHRASES_FR:
            res = cesar.force_brute(cesar.chiffrer(p, 11), "auto")
            self.assertEqual(res.cle, 11)

    def test_force_brute_accepte_un_message_non_normalise(self):
        c = cesar.chiffrer("Le rendez-vous est à minuit, derrière la gare.", 8)
        res = cesar.force_brute(c.lower())
        self.assertEqual(res.cle, 8)

    def test_force_brute_message_court_signale_non_fiable(self):
        # 7 lettres : trop court pour trancher, l'outil doit le dire
        self.assertFalse(cesar.force_brute(cesar.chiffrer("BONJOUR", 3)).fiable)

    def test_force_brute_vide(self):
        with self.assertRaises(ValueError):
            cesar.force_brute("123 !!")


class TestSubstitution(unittest.TestCase):
    def test_generer_cle(self):
        for _ in range(300):
            cle = substitution.generer_cle()
            self.assertEqual(sorted(cle), list(ALPHABET))
            self.assertTrue(all(a != b for a, b in zip(ALPHABET, cle)))

    def test_aller_retour(self):
        for p in PHRASES_FR + PHRASES_EN:
            cle = substitution.generer_cle()
            self.assertEqual(substitution.dechiffrer(substitution.chiffrer(p, cle), cle), p)

    def test_cle_identite(self):
        self.assertEqual(substitution.chiffrer("HELLO", ALPHABET), "HELLO")

    def test_cle_invalide(self):
        for mauvaise in ["", "ABC", "A" * 26, "ABCDEFGHIJKLMNOPQRSTUVWXY", ALPHABET + "A"]:
            with self.assertRaises(ValueError):
                substitution.chiffrer("TEST", mauvaise)


class TestTransposition(unittest.TestCase):
    def test_remplissage_x(self):
        # 7 lettres, 5 colonnes -> 3 X ajoutés
        c = transposition.chiffrer("ABCDEFG", "PORTE")
        self.assertEqual(len(c), 10)
        self.assertEqual(transposition.dechiffrer(c, "PORTE"), "ABCDEFGXXX")

    def test_lettres_repetees_dans_le_motcle(self):
        self.assertEqual(transposition.chiffrer("ABCDEF", "AA"), "ACEBDF")
        self.assertEqual(transposition.dechiffrer("ACEBDF", "AA"), "ABCDEF")

    def test_aller_retour(self):
        for p in PHRASES_FR + PHRASES_EN:
            for mot in ["CLE", "SECURITE", "BIOMETRIE", "A", "ZEBRAS"]:
                clair = transposition.dechiffrer(transposition.chiffrer(p, mot), mot)
                self.assertTrue(clair.startswith(p))
                self.assertEqual(set(clair[len(p):]), set() if len(clair) == len(p) else {"X"})

    def test_motcle_non_normalise(self):
        self.assertEqual(
            transposition.chiffrer("RENDEZVOUSAMIDI", "porte"),
            transposition.chiffrer("RENDEZVOUSAMIDI", "PORTE"))

    def test_erreurs(self):
        with self.assertRaises(ValueError):
            transposition.chiffrer("ABC", "123")
        with self.assertRaises(ValueError):
            transposition.dechiffrer("ABCDE", "CLE")

    def test_tableau(self):
        lignes = transposition.tableau("RENDEZVOUSAMIDI", "PORTE").splitlines()
        self.assertEqual(len(lignes), 3 + 3)


class TestTroisCouches(unittest.TestCase):
    """Enchaînement de plusieurs couches, comme dans le challenge."""

    def test_aller_retour_trois_couches(self):
        clair = "RENDEZVOUSALAGAREAMINUITAPPORTEZLEDOSSIER"
        cle = substitution.generer_cle()
        c = cesar.chiffrer(clair, 5)
        c = substitution.chiffrer(c, cle)
        c = transposition.chiffrer(c, "BIOMETRIE")

        d = transposition.dechiffrer(c, "BIOMETRIE")
        d = substitution.dechiffrer(d, cle)
        d = cesar.dechiffrer(d, 5)
        self.assertTrue(d.startswith(clair))


if __name__ == "__main__":
    unittest.main()
