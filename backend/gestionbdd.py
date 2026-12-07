import sqlite3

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


if __name__ == "__main__":
    gesBdd = GestionnaireBDD("backend/baseDeDonnees/reputation.db")
    print(gesBdd.curseur)