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
        """
        test que l'initBDD a bien créé les 3 tables
        """
        self.gestionnaire.curseur.execute("select name from sqlite_master where type = 'table'")
        resultat = self.gestionnaire.curseur.fetchall()

        nomsTables = []
        for ligne in resultat:
            nomsTables.append(ligne[0])

        self.assertIn("utilisateurs",nomsTables)
        self.assertIn("entites",nomsTables)
        self.assertIn("mentions",nomsTables)

    def testClefEtrangere(self):
        """
        Vérifie que la contrainte de clef étrangère entre entite et utilisateur est respectée
        """
        with self.assertRaises(sqlite3.IntegrityError):
            self.gestionnaire.curseur.execute("insert into entites (utilisateur_id,nom_entite) values (?,?)", (456,"burger king"))

    def testCreationUtilisateur(self):
        """
        Vérifie que creerUtilisateur retourne un succès et un identifiant = 1 (premier utilisateur ajouté)
        Vérifie que le mdp est bien hashé
        """

        resultat = self.gestionnaire.creerUtilisateur("Alice","secret123")
        self.assertTrue(resultat["succes"])
        self.assertEqual(resultat["id"],1)
        self.gestionnaire.curseur.execute("select mot_de_passe from utilisateurs")
        resRequete = self.gestionnaire.curseur.fetchone()[0]
        self.assertNotEqual(resRequete,"secret123")

    def testDoublonUtilisateur(self):
        """
        Vérifie que la création d'un utilisateur avec le même pseudo retourne false
        """
        res1 = self.gestionnaire.creerUtilisateur("Alice","secret123")
        self.assertTrue(res1["succes"])
        
        res2 = self.gestionnaire.creerUtilisateur("Alice","secret123")
        self.assertFalse(res2["succes"])


    def testVerifierConnexion(self):
        """
        Vérifie qu'après création d'un utilisateur, celui ci peut se connecter
        Vérifie que la méthode retourne false si l'utilisateur ne donne pas le bon mdp
        Vérifie que la méthode retourne false si un utilisateur non créé test une connexion
        """
        self.gestionnaire.creerUtilisateur("Alice","secret123")
        resultat = self.gestionnaire.verifierConnexion("Alice","secret123")
        self.assertTrue(resultat["succes"])
        self.assertEqual(resultat["utilisateur"]["id"],1)
        self.assertEqual(resultat["utilisateur"]["nom_utilisateur"],"Alice")
        self.assertNotEqual(resultat["utilisateur"]["id"],12)

        resultatFaux = self.gestionnaire.verifierConnexion("Alice","secret1235")
        self.assertFalse(resultatFaux["succes"])
        resultatFaux = self.gestionnaire.verifierConnexion("Bob","secret123")
        self.assertFalse(resultatFaux["succes"])

if __name__ == "__main__":
    unittest.main()