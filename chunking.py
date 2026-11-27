import json
from collections import Counter

from langchain_text_splitters import RecursiveCharacterTextSplitter

FICHIER_ENTREE = "documents2.jsonl"
FICHIER_SORTIE = "chunks.jsonl"

CHUNK_SIZE = 800            # taille max d'un chunk (en caractères)
CHUNK_OVERLAP = 100         # chevauchement entre morceaux d'une même section
SEUIL_SECTION_COURTE = 200  # en dessous, on fusionne avec la section suivante

# Pages à exclure du corpus (documents non pertinents pour le RAG)
URLS_EXCLUES = ["code-of-conduct"]


def url_exclue(url):
    """True si l'URL contient un des motifs à exclure."""
    return any(motif in url for motif in URLS_EXCLUES)


def supprimer_sections_repetees(documents, seuil=3):
    """Retire les sections identiques présentes dans au moins `seuil` pages."""
    compteur = Counter()
    for doc in documents:
        vues = {(s["section"], s["texte"]) for s in doc["sections"]}
        compteur.update(vues)

    for doc in documents:
        doc["sections"] = [
            s for s in doc["sections"]
            if compteur[(s["section"], s["texte"])] < seuil
        ]
    return documents


def fusionner_sections_courtes(sections, seuil=SEUIL_SECTION_COURTE):
    """Fusionne les sections trop courtes avec la section suivante."""
    fusionnees = []
    en_attente = None  # section courte qui attend d'être rattachée à la suivante

    for sec in sections:
        if en_attente:
            # on garde le titre de la section courte dans le texte pour ne rien perdre
            sec = {
                "section": sec["section"],
                "texte": f"{en_attente['section']}\n{en_attente['texte']}\n{sec['texte']}",
            }
            en_attente = None

        if len(sec["texte"]) < seuil:
            en_attente = sec
        else:
            fusionnees.append(sec)

    # dernière section restée courte : on la rattache à la précédente
    if en_attente:
        if fusionnees:
            fusionnees[-1]["texte"] += f"\n{en_attente['section']}\n{en_attente['texte']}"
        else:
            fusionnees.append(en_attente)

    return fusionnees

def slug_url(url):
    """Dernier segment de l'URL en texte lisible (contient souvent le nom de l'intervenant)."""
    slug = url.split("#")[0].rstrip("/").split("/")[-1].replace("-", " ")
    return "" if slug.isdigit() else slug

def creer_chunks(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = []
    for doc in documents:
        if url_exclue(doc["url"]):
            continue

        # Slug ajouté au préfixe seulement s'il apporte de l'information en plus du titre
        slug = slug_url(doc["url"])
        if slug and slug.lower() in doc["titre"].lower():
            slug = ""

        sections = fusionner_sections_courtes(doc["sections"])

        for sec in sections:
            for morceau in splitter.split_text(sec["texte"]):
                # Chunk quasi vide (ex. "Salle D (11:50 - 15 min)") : on ne l'indexe pas
                if len(morceau.strip()) < 80:
                    continue

                prefixe = f"{doc['titre']} ({slug}) - {sec['section']}" if slug \
                    else f"{doc['titre']} - {sec['section']}"

                chunks.append({
                    "id": len(chunks),
                    "text": f"{prefixe}\n{morceau}",
                    "metadata": {
                        "url": doc["url"],

                        "titre": doc["titre"],
                        "section": sec["section"],
                    },
                })

    return chunks


if __name__ == "__main__":
    # 1. Lire les documents extraits
    documents = []
    with open(FICHIER_ENTREE, "r", encoding="utf-8") as fichier:
        for ligne in fichier:
            if ligne.strip():
                documents.append(json.loads(ligne))

    print("Documents lus :", len(documents))

    # 2. Déduplication (avec log pour vérifier qu'elle n'est pas trop agressive)
    sections_avant = sum(len(d["sections"]) for d in documents)
    documents = supprimer_sections_repetees(documents)
    sections_apres = sum(len(d["sections"]) for d in documents)
    print(
        f"Sections : {sections_avant} avant déduplication "
        f"→ {sections_apres} après "
        f"({sections_avant - sections_apres} supprimées)"
    )

    # 3. Créer les chunks (avec exclusion des pages non pertinentes)
    chunks = creer_chunks(documents)

    # 4. Enregistrer au format JSONL
    with open(FICHIER_SORTIE, "w", encoding="utf-8") as fichier:
        for chunk in chunks:
            fichier.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("Chunks créés :", len(chunks))
    if chunks:
        tailles = [len(c["text"]) for c in chunks]
        print("Taille moyenne d'un chunk :", sum(tailles) // len(tailles), "caractères")

        # Aperçu des URLs conservées
        urls = sorted({c["metadata"]["url"] for c in chunks})
        print(f"\n{len(urls)} URLs uniques dans le corpus :")
        for u in urls:
            print("  -", u)