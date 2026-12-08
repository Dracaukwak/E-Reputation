from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.gestionbdd import GestionnaireBDD
import os

os.makedirs("backend/baseDeDonnees",exist_ok=True)

class UtilisateurForm(BaseModel):
    nom_utilisateur : str
    mot_de_passe : str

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

@app.get("/")
def accueil(): 
    return {"message" : "Bienvenudoes los hermanos"}

@app.post("/inscription")
def inscrire(utilisateur : UtilisateurForm):
    return gestBDD.creerUtilisateur(utilisateur.nom_utilisateur,utilisateur.mot_de_passe)

@app.post("/connexion")
def connexion(utilisateur : UtilisateurForm):
    return gestBDD.verifierConnexion(utilisateur.nom_utilisateur,utilisateur.mot_de_passe)