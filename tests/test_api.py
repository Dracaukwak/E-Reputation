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


