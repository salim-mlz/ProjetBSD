import contextlib
import io
import os
import tempfile
import unittest

try:
    import cv2
    import numpy as np
except ImportError:          # OpenCV absent : les tests d'images sont ignorés
    cv2 = None

from cryptobox import enquete, vigenere
from cryptobox.enquete import ResultatScore, Suspect


class TestNomsDeFichiers(unittest.TestCase):
    def test_noms_avec_numero_de_team(self):
        self.assertEqual(enquete.lire_nom_suspect("x/team25_FRAMBOISE.png"), (25, "FRAMBOISE"))
        self.assertEqual(enquete.lire_nom_suspect("team2_SAFRAN.png"), (2, "SAFRAN"))

    def test_faute_de_frappe_tam(self):
        self.assertEqual(enquete.lire_nom_suspect("tam51_CUMIN.png"), (51, "CUMIN"))

    def test_numero_de_team_inconnu(self):
        self.assertEqual(enquete.lire_nom_suspect("ACACIA.png"), (None, "ACACIA"))
        self.assertEqual(enquete.lire_nom_suspect("acacia.png"), (None, "ACACIA"))

    def test_nom_inutilisable(self):
        with self.assertRaises(ValueError):
            enquete.lire_nom_suspect("123.png")

    def test_dossier_vide(self):
        with tempfile.TemporaryDirectory() as dossier:
            with self.assertRaises(ValueError):
                enquete.charger_suspects(dossier)


class TestDecision(unittest.TestCase):
    @staticmethod
    def classement(*scores):
        return [ResultatScore(Suspect(f"s{i}.png", i, f"CLE{chr(65 + i)}"), s)
                for i, s in enumerate(scores)]

    def test_coupable_au_dessus_du_seuil(self):
        c = self.classement(0.82, 0.54, 0.50)
        self.assertEqual(enquete.trouver_coupable(c).suspect.cle, "CLEA")

    def test_faux_doigt_personne_ne_depasse_le_seuil(self):
        self.assertIsNone(enquete.trouver_coupable(self.classement(0.59, 0.4)))

    def test_le_seuil_est_strict(self):
        self.assertIsNone(enquete.trouver_coupable(self.classement(0.60)))

    def test_faux_jumeau_on_garde_le_meilleur_score(self):
        c = self.classement(0.91, 0.71)      # deux scores hauts : le plus haut gagne
        self.assertEqual(enquete.trouver_coupable(c).suspect.cle, "CLEA")

    def test_extraire_code(self):
        self.assertEqual(enquete.extraire_code("... PAS. LE CODE\nEST ZEBRE."), "ZEBRE")
        self.assertEqual(enquete.extraire_code("le code est abc123"), "ABC123")
        self.assertIsNone(enquete.extraire_code("rien ici"))


def texture(graine):
    """Image de test (560 x 440) : bruit lissé, différent pour chaque graine."""
    bruit = np.random.RandomState(graine).rand(560, 440).astype(np.float32)
    flou = cv2.GaussianBlur(bruit, (0, 0), 3)
    flou = (flou - flou.min()) / (flou.max() - flou.min())
    return (flou * 255).astype(np.uint8)


def trace_depuis(empreinte, angle):
    """Un morceau de 300 x 300 de l'empreinte, tourné de -angle (le score le retourne de +angle)."""
    morceau = empreinte[120:420, 70:370]
    M = cv2.getRotationMatrix2D((150, 150), -angle, 1)
    return cv2.warpAffine(morceau, M, (300, 300), borderMode=cv2.BORDER_REPLICATE)


def score_de_reference(trace, empreinte):
    """Copie mot pour mot du programme de l'énoncé."""
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return meilleur


@unittest.skipIf(cv2 is None, "OpenCV n'est pas installé")
class TestScores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = texture(1), texture(2)
        cls.trace = trace_depuis(cls.a, 21)

    def test_meme_doigt_score_eleve(self):
        self.assertGreater(enquete.score(self.trace, self.a), 0.60)

    def test_autre_doigt_score_bas(self):
        self.assertLess(enquete.score(self.trace, self.b), 0.60)

    def test_identique_au_programme_de_l_enonce(self):
        for empreinte in (self.a, self.b):
            self.assertAlmostEqual(
                enquete.score(self.trace, empreinte), float(score_de_reference(self.trace, empreinte)),
                places=6)

    def test_localisation(self):
        loc = enquete.localiser(self.trace, self.a)
        self.assertEqual(loc.angle, 21)
        # centre du morceau (ligne 120+37*2, colonne 70+37*2) en demi-taille : (72, 97)
        self.assertLessEqual(abs(loc.x - 72), 3)
        self.assertLessEqual(abs(loc.y - 97), 3)


@unittest.skipIf(cv2 is None, "OpenCV n'est pas installé")
class TestEnqueteComplete(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.d = self.dossier.name
        self.empreintes = os.path.join(self.d, "empreintes")
        os.makedirs(self.empreintes)
        for nom, graine in (("team1_ALPHA.png", 1), ("team2_BETA.png", 2), ("GAMMA.png", 3)):
            cv2.imwrite(os.path.join(self.empreintes, nom), texture(graine))
        self.trace = os.path.join(self.d, "trace.png")
        cv2.imwrite(self.trace, trace_depuis(texture(1), 21))
        self.message_clair = "BONJOUR. LE CODE EST ZEBRE."
        self.message = vigenere.chiffrer(self.message_clair, "ALPHA")

    def tearDown(self):
        self.dossier.cleanup()

    def test_coupable_retrouve_et_message_dechiffre(self):
        e = enquete.enqueter(self.trace, self.empreintes, self.message)
        self.assertEqual(e.coupable.suspect.cle, "ALPHA")
        self.assertEqual(e.clair, self.message_clair)
        self.assertEqual(e.reponse, "ZEBRE")
        self.assertEqual(len(e.classement), 3)
        self.assertEqual(e.classement[0].suspect.team, 1)

    def test_faux_doigt_inconnu(self):
        cv2.imwrite(self.trace, trace_depuis(texture(99), 21))     # un doigt qui n'est pas dans la promo
        e = enquete.enqueter(self.trace, self.empreintes, self.message)
        self.assertIsNone(e.coupable)
        self.assertEqual(e.reponse, "INCONNU")

    def test_annotation_et_montage(self):
        sortie = os.path.join(self.d, "annote.png")
        enquete.annoter(self.trace, os.path.join(self.empreintes, "team1_ALPHA.png"), sortie)
        image = cv2.imread(sortie)
        self.assertEqual(image.shape, (560 + 56, 440, 3))
        montage = os.path.join(self.d, "montage.png")
        suspects = enquete.charger_suspects(self.empreintes)[:2]
        enquete.montage(self.trace, suspects, montage)
        self.assertTrue(os.path.getsize(montage) > 0)

    def test_ligne_de_commande(self):
        chemin_message = os.path.join(self.d, "message.txt")
        with open(chemin_message, "w", encoding="utf-8") as f:
            f.write(self.message)
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = enquete.main([self.trace, self.empreintes, "--message", chemin_message])
        self.assertEqual(code, 0)
        self.assertIn("Réponse : ZEBRE", sortie.getvalue())

    def test_image_introuvable(self):
        with self.assertRaises(ValueError):
            enquete.comparer(os.path.join(self.d, "absente.png"), self.empreintes)


if __name__ == "__main__":
    unittest.main()
