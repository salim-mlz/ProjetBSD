import os
import tempfile
import unittest

from cryptobox import empreintes, rsa


class TestRSAExemplesEnonce(unittest.TestCase):
    def test_petites_cles(self):
        c = rsa.calculer_cles(5, 11, 3)
        self.assertEqual((c.n, c.phi, c.d), (55, 40, 27))

    def test_chiffrer_dechiffrer_nombre(self):
        self.assertEqual(rsa.chiffrer(9, 3, 55), 14)
        self.assertEqual(rsa.dechiffrer(14, 27, 55), 9)

    def test_mot_bsd(self):
        self.assertEqual(rsa.chiffrer_mot("BSD", 3, 55), [1, 2, 27])
        self.assertEqual(rsa.dechiffrer_mot([1, 2, 27], 27, 55), "BSD")

    def test_cles_61_53(self):
        c = rsa.calculer_cles(61, 53, 17)
        self.assertEqual((c.n, c.d), (3233, 2753))
        self.assertEqual(rsa.chiffrer(65, 17, 3233), 2790)
        self.assertEqual(rsa.dechiffrer(2790, 2753, 3233), 65)


class TestRSA(unittest.TestCase):
    def test_puissance_mod_comme_pow(self):
        # pow() n'est utilisé qu'ici, dans le test, pour vérifier notre fonction
        for m in range(0, 40):
            for e in range(0, 15):
                for n in (7, 55, 3233):
                    self.assertEqual(rsa.puissance_mod(m, e, n), pow(m, e, n))

    def test_verifier_e(self):
        self.assertTrue(rsa.verifier_e(3, 40))
        self.assertFalse(rsa.verifier_e(4, 40))     # 2 divise 4 et 40
        self.assertFalse(rsa.verifier_e(5, 40))     # 5 divise 5 et 40

    def test_trouver_d(self):
        self.assertEqual(rsa.trouver_d(3, 40), 27)
        self.assertEqual(rsa.trouver_d(17, 3120), 2753)

    def test_aller_retour_toutes_les_lettres(self):
        for p, q, e in [(5, 11, 3), (61, 53, 17), (37, 43, 19), (7, 11, 7)]:
            c = rsa.calculer_cles(p, q, e)
            mot = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            nombres = rsa.chiffrer_mot(mot, c.e, c.n)
            self.assertEqual(rsa.dechiffrer_mot(nombres, c.d, c.n), mot)

    def test_cles_invalides(self):
        with self.assertRaises(ValueError):
            rsa.calculer_cles(4, 11, 3)         # 4 n'est pas premier
        with self.assertRaises(ValueError):
            rsa.calculer_cles(5, 5, 3)          # p = q
        with self.assertRaises(ValueError):
            rsa.calculer_cles(3, 7, 5)          # n = 21 <= 25
        with self.assertRaises(ValueError):
            rsa.calculer_cles(5, 11, 5)         # e partage un facteur avec φ = 40
        with self.assertRaises(ValueError):
            rsa.calculer_cles(5, 11, 1)         # e trop petit

    def test_message_trop_grand(self):
        with self.assertRaises(ValueError):
            rsa.chiffrer(55, 3, 55)

    def test_dechiffrement_avec_mauvaise_cle_signale_l_erreur(self):
        with self.assertRaises(ValueError):
            rsa.dechiffrer_mot([14], 5, 55)     # 14^5 mod 55 n'est pas une lettre

    def test_lire_nombres(self):
        self.assertEqual(rsa.lire_nombres("1 2,3\n4"), [1, 2, 3, 4])
        with self.assertRaises(ValueError):
            rsa.lire_nombres("1 deux 3")


class TestCasseRSA(unittest.TestCase):
    def test_factoriser(self):
        self.assertEqual(rsa.factoriser(55), (5, 11))
        self.assertEqual(rsa.factoriser(3233), (53, 61))
        with self.assertRaises(ValueError):
            rsa.factoriser(53)                  # premier

    def test_casser_retrouve_d_et_dechiffre(self):
        publique_n, publique_e = 3233, 17
        chiffre = rsa.chiffrer_mot("CRYPTO", publique_e, publique_n)
        cles = rsa.casser(publique_n, publique_e)
        self.assertEqual(cles.d, 2753)
        self.assertEqual(rsa.dechiffrer_mot(chiffre, cles.d, cles.n), "CRYPTO")


class TestSHA256(unittest.TestCase):
    def test_vecteurs_enonce(self):
        self.assertEqual(empreintes.sha256_texte("abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(empreintes.sha256_texte(""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(empreintes.sha256_texte("BSD"),
                         "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93")

    def test_fichiers(self):
        with tempfile.TemporaryDirectory() as dossier:
            a, b, c = (os.path.join(dossier, nom) for nom in ("a.txt", "b.txt", "c.txt"))
            for chemin, contenu in ((a, b"abc"), (b, b"abc"), (c, b"abd")):
                with open(chemin, "wb") as f:
                    f.write(contenu)
            self.assertEqual(empreintes.sha256_fichier(a), empreintes.sha256_texte("abc"))
            self.assertTrue(empreintes.comparer_fichiers(a, b)[0])
            self.assertFalse(empreintes.comparer_fichiers(a, c)[0])

    def test_gros_fichier_lu_par_blocs(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "gros.bin")
            contenu = b"0123456789" * 50_000          # 500 Ko, plus que la taille d'un bloc
            with open(chemin, "wb") as f:
                f.write(contenu)
            import hashlib
            self.assertEqual(empreintes.sha256_fichier(chemin), hashlib.sha256(contenu).hexdigest())

    def test_fichier_introuvable(self):
        with self.assertRaises(ValueError):
            empreintes.sha256_fichier("/ce/fichier/n/existe/pas")


class TestMotDePasse(unittest.TestCase):
    def test_retrouve_un_mot_de_3_lettres(self):
        self.assertEqual(
            empreintes.casser_mot_de_passe(
                "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93", 3), "BSD")

    def test_retrouve_un_mot_de_4_lettres(self):
        self.assertEqual(
            empreintes.casser_mot_de_passe(empreintes.sha256_texte("ZZZZ")), "ZZZZ")
        self.assertEqual(
            empreintes.casser_mot_de_passe(empreintes.sha256_texte("AAAA").upper()), "AAAA")

    def test_absent(self):
        self.assertIsNone(empreintes.casser_mot_de_passe(empreintes.sha256_texte("abcd"), 2))

    def test_empreinte_invalide(self):
        for mauvaise in ["", "abc", "z" * 64]:
            with self.assertRaises(ValueError):
                empreintes.casser_mot_de_passe(mauvaise)


if __name__ == "__main__":
    unittest.main()
