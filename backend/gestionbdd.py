import sqlite3
import hashlib

class GestionnaireBDD:

    def __init__(self,chemin:str):
        self.chemin = chemin
        self.openConnection(chemin)

    def openConnection(self,chemin:str):
        self.connexion = sqlite3.connect(chemin,check_same_thread=False)
        self.curseur = self.connexion.cursor()
        self.curseur.execute("PRAGMA foreign_keys = ON")

    def closeConnection(self):
        self.curseur.close()
        self.connexion.close()

    def initBDD(self):
        self.curseur.execute("""create table if not exists utilisateurs(
            id integer primary key autoincrement,
            nom_utilisateur text unique not null,
            mot_de_passe text not null
            )
        """)

        self.curseur.execute("""create table if not exists entites(
            id integer primary key autoincrement,
            utilisateur_id integer not null,
            nom_entite text not null,

            foreign key (utilisateur_id) references utilisateurs(id)
        )
        """)

        self.curseur.execute("""create table if not exists mentions(
            id integer primary key autoincrement,
            entite_id integer not null,
            source text not null,
            url text unique not null,
            texte_brut text not null,
            texte_nettoye text,
            date_publication text,
            foreign key (entite_id) references entites(id)
        
        )
        
        """)

        self.connexion.commit()

    def afficherTables(self,nomTable : str):
        if nomTable not in ["utilisateurs","mentions","entites"]:
            return {"succes" : False, "erreur" : "Table inexistante dans la base"}
        self.curseur.execute(f"select * from {nomTable} ")
        return self.curseur.fetchall()

    def hacherMotDePasse(self,motDePasse : str) -> str:
        return hashlib.sha256(motDePasse.encode("utf-8")).hexdigest()

    def creerUtilisateur(self, nomUtilisateur : str, motDePasse : str)-> dict:
        hash = self.hacherMotDePasse(motDePasse)

        try:
            self.curseur.execute(
                "insert into utilisateurs (nom_utilisateur, mot_de_passe) values (?,?)",
                (nomUtilisateur,hash)
            )
            self.connexion.commit()
            return {"succes" : True, "id" : self.curseur.lastrowid}
        except sqlite3.IntegrityError:
            return {"succes" : False, "erreur" : "Ce pseudo est déjà utilisé"}

    def verifierConnexion(self, nomUtilisateur : str, motDePasse : str)-> dict:
        hash = self.hacherMotDePasse(motDePasse)
        self.curseur.execute("select id,nom_utilisateur from utilisateurs where nom_utilisateur = ? and mot_de_passe = ?  ",(nomUtilisateur,hash))
        ligne = self.curseur.fetchone()

        if ligne:
            return  {"succes" : True, "utilisateur" : {"id" : ligne[0],"nom_utilisateur" : ligne[1]}}
        return {"succes" : False, "erreur" : "Pseudo ou mot de passe incorrect"} 

if __name__ == "__main__":
    gesBdd = GestionnaireBDD("backend/baseDeDonnees/reputation.db")
    print(gesBdd.curseur)