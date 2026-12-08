from backend.gestionbdd import GestionnaireBDD
from backend.collecteur import CollecteurDonnees
import hashlib

if __name__ == "__main__":

    ###################################################################################
    ################################## creation tables #################################
    ####################################################################################
    gbdd = GestionnaireBDD("backend/baseDeDonnees/test_bourrin_gestionnaire.db")
    gbdd.initBDD()
    gbdd.curseur.execute("select name from sqlite_master where type = 'table'")
    res = gbdd.curseur.fetchall()
    print(res)
    print(res[0])

    ####################################################################################
    ################################## Hash ############################################
    ####################################################################################

    t = "wouahhhhhhhh"
    h = hashlib.sha256(t.encode("utf-8")).hexdigest()
    print(h)

    ####################################################################################
    ###################################inscription et connexion ########################
    ####################################################################################
    
    print(gbdd.creerUtilisateur("megaman","123"))
    
    print(gbdd.afficherTables("utilisateurs"))

    print(gbdd.verifierConnexion("megaman","123"))

    print(gbdd.verifierConnexion("megaman","1234"))
    print(gbdd.verifierConnexion("megaman","123")["utilisateur"]["id"])

    gbdd.curseur.execute("select mot_de_passe from utilisateurs")
    res = gbdd.curseur.fetchone()
    print(res[0])


    ####################################################################################
    ###################################entite########################
    ####################################################################################
    gbdd.restart()
    print(gbdd.creerUtilisateur("megaman","123"))
    print(gbdd.ajouterEntite(1,"BK"))
    print(gbdd.ajouterEntite(1,"Mcdo"))

    entitesuser = gbdd.getEntitesUtilisateur(1)
    print(entitesuser)
    

    ####################################################################################
    ################################### Collecteur ########################
    ####################################################################################

    collect = CollecteurDonnees()
    reponse = collect.collecterGoogleNews("Burger King",5)
    print(reponse)

    reponse = collect.collecterReddit("Burger King",5)
    print(reponse)