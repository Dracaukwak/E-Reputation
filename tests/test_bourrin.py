from backend.gestionbdd import GestionnaireBDD

gbdd = GestionnaireBDD("backend/baseDeDonnees/test_bourrin_gestionnaire.db")
gbdd.initBDD()
gbdd.curseur.execute("select name from sqlite_master where type = 'table'")
res = gbdd.curseur.fetchall()
print(res)
print(res[0])