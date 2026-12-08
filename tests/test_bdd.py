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
        Vérifie que l'initBDD a bien créé les 3 tables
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

    def testAjouterEtLireEntites(self):
        self.gestionnaire.creerUtilisateur("Alice","123")
        self.gestionnaire.ajouterEntite(1,"Burger King")
        self.gestionnaire.ajouterEntite(1,"McDonald's")
        entitesUtilisateur = self.gestionnaire.getEntitesUtilisateur(1)
        self.assertEqual(entitesUtilisateur[0]["id"],1)
        self.assertEqual(entitesUtilisateur[0]["utilisateur_id"],1)
        self.assertEqual(entitesUtilisateur[0]["nom_entite"],"Burger King")

        self.assertEqual(entitesUtilisateur[1]["id"],2)
        self.assertEqual(entitesUtilisateur[1]["utilisateur_id"],1)
        self.assertEqual(entitesUtilisateur[1]["nom_entite"],"McDonald's")

    def testIsolationDonneeUtilisateurs(self):
        self.gestionnaire.creerUtilisateur("Alice","123")
        self.gestionnaire.creerUtilisateur("Bob","secret")
        self.gestionnaire.ajouterEntite(1,"Burger King")
        self.gestionnaire.ajouterEntite(2,"Quick")

        entiteAlice = self.gestionnaire.getEntitesUtilisateur(1)
        entiteBob = self.gestionnaire.getEntitesUtilisateur(2)

        self.assertEqual(len(entiteAlice),1)
        self.assertEqual(len(entiteBob),1)

        self.assertEqual(entiteAlice[0]["id"],1)
        self.assertEqual(entiteAlice[0]["utilisateur_id"],1)
        self.assertEqual(entiteAlice[0]["nom_entite"],"Burger King")

        self.assertEqual(entiteBob[0]["id"],2)
        self.assertEqual(entiteBob[0]["utilisateur_id"],2)
        self.assertEqual(entiteBob[0]["nom_entite"],"Quick")

    def testInsererEtLireMentions(self):
        self.gestionnaire.creerUtilisateur("Alice","123")
        self.gestionnaire.ajouterEntite(1,"Burger King")
        self.gestionnaire.ajouterMentions(1,[{"source": "Evian","url" : "google.fr","texte_brut" : "BK c'est vraiment, des burgers fumants", "texte_nettoye": "vraiment, fumants","date_publication" : "1999-09-12"}])
        self.gestionnaire.ajouterMentions(1,[{"source": "Wiki","url" : "wikipedia.com","texte_brut" : "BK est une entreprise", "texte_nettoye": "entreprise","date_publication" : "2026-01-28"}])

        mentions = self.gestionnaire.getMentionsEntite(1)

        self.assertEqual(len(mentions),2)
        self.assertEqual(mentions[0]["id"],2)
        self.assertEqual(mentions[0]["entite_id"],1)
        self.assertEqual(mentions[0]["source"],"Wiki")
        self.assertEqual(mentions[0]["url"],"wikipedia.com")
        self.assertEqual(mentions[0]["texte_brut"],"BK est une entreprise")


        self.assertEqual(mentions[1]["id"],1)
        self.assertEqual(mentions[1]["entite_id"],1)
        self.assertEqual(mentions[1]["source"],"Evian")
        self.assertEqual(mentions[1]["url"],"google.fr")
        self.assertEqual(mentions[1]["texte_brut"],"BK c'est vraiment, des burgers fumants")

    def testDoublonUrlMentions(self):
        self.gestionnaire.creerUtilisateur("Alice","123")
        self.gestionnaire.ajouterEntite(1,"Burger King")
        nbAjout = self.gestionnaire.ajouterMentions(1,[{"source": "Evian","url" : "google.fr","texte_brut" : "BK c'est vraiment, des burgers fumants", "texte_nettoye": "vraiment, fumants","date_publication" : "12_09_1999"},
                                                 {"source": "Wiki","url" : "google.fr","texte_brut" : "BK est une entreprise", "texte_nettoye": "entreprise","date_publication" : "14_11_2026"}
                                                 ])
        self.assertEqual(nbAjout,1)
        mentions = self.gestionnaire.getMentionsEntite(1)
        self.assertEqual(len(mentions),1)
         
if __name__ == "__main__":
    unittest.main()