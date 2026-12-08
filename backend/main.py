from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.gestionbdd import GestionnaireBDD
from backend.collecteur import CollecteurDonnees
import os

os.makedirs("backend/baseDeDonnees",exist_ok=True)

class UtilisateurForm(BaseModel):
    nom_utilisateur : str
    mot_de_passe : str

class EntiteForm(BaseModel):
    utilisateur_id : int
    nom_entite : str

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

gestBDD = GestionnaireBDD("backend/baseDeDonnees/reputation.db")
gestBDD.initBDD()

collecteur = CollecteurDonnees()

@app.get("/")
def accueil(): 
    return {"message" : "Bienvenudoes los hermanos"}

@app.post("/inscription")
def inscrire(utilisateur : UtilisateurForm):
    return gestBDD.creerUtilisateur(utilisateur.nom_utilisateur,utilisateur.mot_de_passe)

@app.post("/connexion")
def connexion(utilisateur : UtilisateurForm):
    return gestBDD.verifierConnexion(utilisateur.nom_utilisateur,utilisateur.mot_de_passe)

@app.post("/entites")
def ajouterEntite(entite: EntiteForm):
    return gestBDD.ajouterEntite(entite.utilisateur_id,entite.nom_entite)

@app.get("/entites/{utilisateur_id}")
def getEntitesUtilisateur(utilisateur_id : int):
    return gestBDD.getEntitesUtilisateur(utilisateur_id)

@app.get("/mentions/{entite_id}")
def getMentionsEntite(entite_id : int):
    return gestBDD.getMentionsEntite(entite_id)

@app.post("/collecter/{entite_id}")
def collecter(entite_id : int, mot_cle:str):
    messages = collecteur.collecterGoogleNews(mot_cle)
    nb = gestBDD.ajouterMentions(entite_id,messages)
    return {"succes":True,"nouveaux_messages" : nb,"total_trouve" : len(messages)}