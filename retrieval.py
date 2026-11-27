import json
import numpy as np
from sentence_transformers import SentenceTransformer

modele = SentenceTransformer("intfloat/multilingual-e5-base")
vecteurs = np.load("embeddings.npy")
with open("chunks_metadata.json", encoding="utf-8") as f:
    chunks = json.load(f)

assert vecteurs.shape[0] == len(chunks), "Désalignement embeddings / metadata !"

PENALITE_TALKS = 0.03

def chemin(url):
    return url.replace("https://www.codeursenseine.com", "").split("#")[0].rstrip("/")

def est_un_talk(url):
    return chemin(url).startswith("/2026/programme/")

def rechercher(question, k=5, max_talks=1):
    q = modele.encode(["query: " + question], normalize_embeddings=True)[0]
    scores = vecteurs @ q
    if PENALITE_TALKS:
        penalites = np.array([est_un_talk(c["metadata"]["url"]) for c in chunks], dtype=float)
        scores = scores - PENALITE_TALKS * penalites
    top = np.argsort(scores)[::-1]

    resultats = []
    vus = {}
    nb_talks = 0
    for i in top:
        url = chunks[int(i)]["metadata"]["url"]
        if est_un_talk(url):
            if nb_talks >= max_talks:
                continue
            nb_talks += 1
        if vus.get(url, 0) >= 1:   # max_par_url=1
            continue
        vus[url] = 1
        resultats.append((int(i), float(scores[int(i)])))
        if len(resultats) == k:
            break
    return resultats