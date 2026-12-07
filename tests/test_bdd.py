import unittest
import os
from backend.gestionbdd import GestionnaireBDD
import sqlite3


class TestGestionnaireBDD(unittest.TestCase):

    def setUp(self):
        self.chemin = "backend/baseDeDonnees/test_gestionnaire.db"
        self.gestionnaire = GestionnaireBDD(self.chemin)
        self.gestionnaire.initBDD()

    def tearDown(self):
        self.gestionnaire.closeConnection()
        if os.path.exists(self.chemin):
            os.remove(self.chemin)

    def testCreationTables(self):
        self.gestionnaire.curseur.execute("select name from sqlite_master where type = 'table'")
        resultat = self.gestionnaire.curseur.fetchall()

        nomsTables = []
        for ligne in resultat:
            nomsTables.append(ligne[0])

        self.assertIn("utilisateurs",nomsTables)
        self.assertIn("entites",nomsTables)
        self.assertIn("mentions",nomsTables)

    def testClefEtrangere(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.gestionnaire.curseur.execute("insert into entites (utilisateur_id,nom_entite) values (?,?)", (456,"burger king"))

if __name__ == "__main__":
    unittest.main()