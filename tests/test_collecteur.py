import unittest
from backend.collecteur import CollecteurDonnees
class TestCollecteur(unittest.TestCase):

    def setUp(self) -> None:
        self.collecteur = CollecteurDonnees()
    def testNettoyerTexte(self):
        textePropre = self.collecteur.nettoyerTexte("INCROYABLE !! Burger King [https://bk.fr](https://bk.fr)   est top !!")
        self.assertEqual(textePropre,"incroyable burger king est top")
        self.assertEqual(self.collecteur.nettoyerTexte("BONJOUR !!"),"bonjour")
        self.assertEqual(self.collecteur.nettoyerTexte("BuRgEr      KIng"),"burger king")
        self.assertEqual(self.collecteur.nettoyerTexte("très bon café !"),"très bon café")

    def testCollecterGooleNews(self):
        listeReponse = self.collecteur.collecterGoogleNews("Burger King",limite=5)
        self.assertGreater(len(listeReponse),0)

        premierResultat = listeReponse[0]
        self.assertIn("source",premierResultat)
        self.assertIn("url",premierResultat)
        self.assertIn("texte_brut",premierResultat)
        self.assertIn("texte_nettoye",premierResultat)
        self.assertIn("date_publication",premierResultat)