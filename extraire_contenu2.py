import json
import re
import time

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0"}

BALISES_A_SUPPRIMER = [
    "script", "style", "nav", "footer", "header", "aside",
    "form", "noscript", "iframe", "svg",
     "button", "input", "select", "textarea"
]

# Mots-clés de classes/id typiques des éléments parasites
MOTS_PARASITES = re.compile(r"cookie|consent|banner|popup|modal|menu|sidebar|breadcrumb", re.I)
TITRES=("h1","h2","h3","h4","h5","h6")

def extraire_sections(contenu_principal):
    """Découpe le contenu en sections (titre h1 à h6 + texte associé)."""
    sections = []
    titre_courant = "Introduction"
    buffer = []

    for el in contenu_principal.find_all([*TITRES, "p", "li"]):
        # éviter les doublons (ex. <li> qui contient un <p>)
        if el.name in ("p", "li") and el.find(["p", "li"]):
            continue

        if el.name in TITRES:
            if buffer:
                sections.append({"section": titre_courant, "texte": "\n".join(buffer)})
                buffer = []
            titre_courant = el.get_text(" ", strip=True)
        else:
            texte = el.get_text(" ", strip=True)
            if texte:
                buffer.append(texte)

    if buffer:
        sections.append({"section": titre_courant, "texte": "\n".join(buffer)})

    return sections


def extraire_contenu(url):
    try:
        # 1. Récupérer la page HTML
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # 2. Titre : <h1> en priorité, sinon <title>
        h1 = soup.find("h1")
        if h1 and h1.get_text(strip=True):
            titre = h1.get_text(" ", strip=True)
        elif soup.title:
            titre = soup.title.get_text(strip=True)
        else:
            titre = "Sans titre"

        # 3. Supprimer les éléments inutiles
        for element in soup(BALISES_A_SUPPRIMER):
            element.decompose()

        # Supprimer les blocs parasites repérés par leur class ou id
        for element in soup.find_all(attrs={"class": MOTS_PARASITES}):
            element.decompose()
        for element in soup.find_all(attrs={"id": MOTS_PARASITES}):
            element.decompose()

        # 4. Identifier le contenu principal
        contenu_principal = (
            soup.find("main")
            or soup.find("article")
            or soup.body
            or soup
        )

        # 5. Extraire les sections (en gardant la structure)
        sections = extraire_sections(contenu_principal)

        if not sections:
            return None

        return {
            "url": response.url,
            "titre": titre,
            "sections": sections,
        }

    except requests.exceptions.RequestException as erreur:
        print("Erreur lors de la récupération :", url, erreur)
        return None


if __name__ == "__main__":
    # Lire les URLs
    with open("urls.txt", "r", encoding="utf-8") as fichier:
        urls = [ligne.strip() for ligne in fichier if ligne.strip()]

    # Extraire le contenu de toutes les pages
    documents = []
    for url in urls:
        print("Extraction :", url)
        document = extraire_contenu(url)
        if document:
            documents.append(document)
        time.sleep(1)  # politesse envers le serveur

    # Enregistrer au format JSONL
    with open("documents2.jsonl", "w", encoding="utf-8") as fichier:
        for document in documents:
            fichier.write(json.dumps(document, ensure_ascii=False) + "\n")

    print("Nombre de documents extraits :", len(documents))