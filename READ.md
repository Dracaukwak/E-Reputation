## RAPPELS DE LA MUERTE
Pour envoyer les librairies utilisées dans le fichier : `pip freeze > requirements.txt` 

Pour installer les librairies : `pip install -r requierements.txt`

Pour lancer les tests : `python -m unittest discover -s tests` 

Pour lancer un test : `python -m unittest tests.test_bdd`

Pour lancer un fichier : `python -m module.fichier` sans le .py, -m pour partir de la racine du projet, module est optionnel si le fichier est à la racine

Pour lancer le serveur : `uvicorn backend.main:app --reload`

