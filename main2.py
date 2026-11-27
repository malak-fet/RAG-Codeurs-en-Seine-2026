from collections import deque
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import time



def url_valide(url):
    parsed = urlparse(url)
    # Vérifier le domaine
    if parsed.netloc.lower() not in (
        "www.codeursenseine.com",
        "codeursenseine.com"
    ):
        return False

    # Vérifier le protocole
    if parsed.scheme not in ("http", "https"):
        return False

    # Garder uniquement la partie 2026
    chemin = parsed.path

    if chemin != "/2026" and not chemin.startswith("/2026/"):
        return False

    # Exclure certains fichiers
    extensions = (
        ".pdf", ".jpg", ".jpeg", ".png",
        ".gif", ".zip", ".svg", ".css", ".js"
    )

    if chemin.lower().endswith(extensions):
        return False

    return True


# URL de départ
url_depart = "https://www.codeursenseine.com/2026"

# File des URLs à visiter
urls_a_visiter = deque([(url_depart, 0)])#FIFO (url_depart, profondeur)

# Ensemble des URLs déjà visitées
urls_visitees = set()

# Configuration
MAX_PAGES = 50
MAX_PROFONDEUR = 2

# Session HTTP
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

while urls_a_visiter and len(urls_visitees) < MAX_PAGES:

    # Récupérer la prochaine URL et sa profondeur
    url, profondeur = urls_a_visiter.popleft()

    # Ignorer les URLs déjà visitées
    if url in urls_visitees:
        continue

    # Vérifier la validité
    if not url_valide(url):
        continue

    try:
        print("Visite :", url)

        # Télécharger la page
        response = session.get(url, timeout=20)
        time.sleep(1)
        response.raise_for_status()

        # Vérifier le type de contenu
        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            continue

        # Ajouter l'URL aux pages visitées
        url = response.url
        urls_visitees.add(url)

        # Analyser le HTML
        html=response.text
        soup = BeautifulSoup(html, "html.parser")

        # Arrêter l'exploration si profondeur maximale atteinte
        if profondeur >= MAX_PROFONDEUR:
            continue

        # Extraire les liens
        for balise in soup.find_all("a"):

            href = balise.get("href")

            if not href:
                continue

            # Transformer en URL absolue
            nouvelle_url = urljoin(url, href)

            # Vérifier si le lien est pertinent
            if url_valide(nouvelle_url):

                if nouvelle_url not in urls_visitees:
                    urls_a_visiter.append(
                        (nouvelle_url, profondeur + 1)
                    )

        

    except requests.RequestException as erreur:
        print("Erreur :", url, erreur)

# Afficher le résultat
print("\nNombre de pages visitées :", len(urls_visitees))

# Sauvegarder les URLs
with open("urls.txt", "w", encoding="utf-8") as fichier:

    for url in sorted(urls_visitees):
        fichier.write(url + "\n")
