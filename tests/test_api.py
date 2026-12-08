import os
import unittest
from fastapi.testclient import TestClient
import backend.main as main_module
from backend.gestionbdd import GestionnaireBDD

client = TestClient(main_module.app)

class TestAPI(unittest.TestCase):


    @classmethod
    def setUpClass(cls) -> None:
        main_module.gestBDD.closeConnection()

    def setUp(self) -> None:
        
        self.chemin_test = "backend/baseDeDonnees/test_api.db"
        main_module.gestBDD = GestionnaireBDD(self.chemin_test)
        main_module.gestBDD.initBDD()

    def tearDown(self) -> None:
        main_module.gestBDD.closeConnection()
        if os.path.exists(self.chemin_test):
            os.remove(self.chemin_test)

    def testAccueil(self):
        reponse = client.get("/")
        self.assertEqual(reponse.json()["message"],"Bienvenudoes los hermanos")

    def testIncriptionEtDoublon(self):
        donnees = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        reponse = client.post("/inscription",json=donnees)
        self.assertEqual(reponse.status_code,200)
        self.assertTrue(reponse.json()["succes"])
        self.assertEqual(reponse.json()["id"],1)

        reponse = client.post("/inscription",json=donnees)
        self.assertFalse(reponse.json()["succes"])

    def testConnexion(self):
        donnees = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        mauvaiseDonnees = {"nom_utilisateur" : "Alice", "mot_de_passe":"abc"}
        client.post("/inscription",json=donnees)

        reponse = client.post("/connexion",json=donnees)
        self.assertTrue(reponse.json()["succes"])
        self.assertEqual(reponse.json()["utilisateur"]["id"],1)
        self.assertEqual(reponse.json()["utilisateur"]["nom_utilisateur"],"Alice")

        reponse = client.post("/connexion",json=mauvaiseDonnees)
        self.assertFalse(reponse.json()["succes"])
        self.assertEqual(reponse.json()["erreur"],"Pseudo ou mot de passe incorrect")

    def testAjouterEtLireEntites(self):
        donneesUtilisateur = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        client.post("/inscription",json=donneesUtilisateur)

        donneesEntite = {"utilisateur_id" : 1, "nom_entite" : "Burger King"}
        reponseAjoutEntite = client.post("/entites",json = donneesEntite)

        self.assertTrue(reponseAjoutEntite.json()["succes"])
        self.assertEqual(reponseAjoutEntite.json()["nom_entite"],"Burger King")
        reponseGetEntite = client.get("/entites/1")
        self.assertEqual(reponseGetEntite.json()[0]["id"],1)
        self.assertEqual(reponseGetEntite.json()[0]["utilisateur_id"],1)
        self.assertEqual(reponseGetEntite.json()[0]["nom_entite"],"Burger King")

    def testIsolationAPI(self):
        donneesUtilisateur = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        client.post("/inscription",json=donneesUtilisateur)

        donneesUtilisateur = {"nom_utilisateur" : "Bob", "mot_de_passe":"papou"}
        client.post("/inscription",json=donneesUtilisateur)

        donneesEntite = {"utilisateur_id" : 1, "nom_entite" : "Burger King"}
        reponseAjoutEntite = client.post("/entites",json = donneesEntite)

        donneesEntite = {"utilisateur_id" : 2, "nom_entite" : "Quick"}
        reponseAjoutEntite = client.post("/entites",json = donneesEntite)

        reponseGetEntite1 = client.get("/entites/1")
        self.assertEqual(len(reponseGetEntite1.json()),1)
        self.assertEqual(reponseGetEntite1.json()[0]["id"],1)
        self.assertEqual(reponseGetEntite1.json()[0]["utilisateur_id"],1)
        self.assertEqual(reponseGetEntite1.json()[0]["nom_entite"],"Burger King")

        reponseGetEntite2 = client.get("/entites/2")
        self.assertEqual(len(reponseGetEntite2.json()),1)
        self.assertEqual(reponseGetEntite2.json()[0]["id"],2)
        self.assertEqual(reponseGetEntite2.json()[0]["utilisateur_id"],2)
        self.assertEqual(reponseGetEntite2.json()[0]["nom_entite"],"Quick")

    def testLireMentions(self):
        donneesUtilisateur = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        client.post("/inscription",json=donneesUtilisateur)

        donneesEntite = {"utilisateur_id" : 1, "nom_entite" : "Burger King"}
        reponseAjoutEntite = client.post("/entites",json = donneesEntite)

        main_module.gestBDD.ajouterMentions(1,[{"source": "Evian","url" : "google.fr","texte_brut" : "BK c'est vraiment, des burgers fumants", "texte_nettoye": "vraiment, fumants","date_publication" : "1999-09-12"}])

        reponseGetMention = client.get("/mentions/1")
        self.assertEqual(reponseGetMention.json()[0]["source"],"Evian")
        self.assertEqual(reponseGetMention.json()[0]["url"],"google.fr")
        self.assertEqual(reponseGetMention.json()[0]["entite_id"],1)
        self.assertEqual(reponseGetMention.json()[0]["date_publication"],"1999-09-12")

    def testCollecterApi(self):
        donneesUtilisateur = {"nom_utilisateur" : "Alice", "mot_de_passe":"123654"}
        client.post("/inscription",json=donneesUtilisateur)

        donneesEntite = {"utilisateur_id" : 1, "nom_entite" : "Burger King"}
        reponseAjoutEntite = client.post("/entites",json = donneesEntite)

        reponse = client.post("/collecter/1?mot_cle=Burger%20King")
        self.assertTrue(reponse.json()["succes"])
        reponseGetMention = client.get("/mentions/1")
        
        #print(reponseGetMention.json())
        self.assertEqual(reponseGetMention.json()[0]["entite_id"],1)
