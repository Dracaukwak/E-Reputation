import re
import urllib.parse
from datetime import datetime
import requests
from bs4 import BeautifulSoup

class CollecteurDonnees:
    TIMEOUT = 10

    def nettoyerTexte(self,texte : str)-> str:
        """
        Nettoie le texte(str) :
        Le met en minuscule
        Retire les caractères spéciaux
        Retire les espaces multiples
        """
        texte = texte.lower()
        texte = re.sub(r"http\S+","",texte)
        texte = re.sub(r"[^a-z0-9àâäéèêëïîôöùûüç\s]", " ", texte)
        texte = re.sub(r"\s+"," ",texte.strip())
        return texte

    def collecterGoogleNews(self,mot_cle : str,limite : int =15) -> list:
        """
        Interroge google news rss et extrait le titre, le lien, et nettoie le texte
        filtre les textes de moins de 10 caractères (pour l'instant)
        """

        # ex: "Burger King" -> "Burger%20King"
        requete = urllib.parse.quote(mot_cle)
        urlFlux = f"https://news.google.com/rss/search?q={requete}&hl=fr&gl=FR&ceid=FR:fr"
        try:
            reponse = requests.get(urlFlux,timeout=10)
            if reponse.status_code !=200:
                return []
            soupe = BeautifulSoup(reponse.text,"html.parser")
        except requests.RequestException:
            return []
        
        resulats = []

        for item in soupe.find_all("item")[:limite]:
            titre = item.title.text if item.title else ""
            lien = str(item.link.next_sibling).strip() if (item.link and item.link.next_sibling) else ""
            date = datetime.now().strftime("%Y-%m-%d")
            textePropre = self.nettoyerTexte(titre)

            if len(textePropre) >=10:
                resulats.append({
                    "source" : "Google News",
                    "url" : lien,
                    "texte_brut" : titre,
                    "texte_nettoye": textePropre,
                    "date_publication" : date
                })
        return resulats

