import json
import numpy as np
from sentence_transformers import SentenceTransformer

FICHIER_CHUNKS = "chunks.jsonl"
FICHIER_VECTEURS = "embeddings.npy"
FICHIER_METADATA = "chunks_metadata.json"

# Modèle multilingue (français inclus), 768 dimensions, rapide
NOM_MODELE = "intfloat/multilingual-e5-base"
BATCH_SIZE = 32


def charger_chunks(chemin):
    chunks = []
    with open(chemin, "r", encoding="utf-8") as fichier:
        for ligne in fichier:
            if ligne.strip():
                chunks.append(json.loads(ligne))
    return chunks


def calculer_embeddings(chunks, modele):
    textes = ["passage: " + chunk["text"] for chunk in chunks]   # <- préfixe ajouté
    vecteurs = modele.encode(
        textes,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,
    )
    return np.array(vecteurs, dtype="float32")



if __name__ == "__main__":
    # 1. Charger les chunks
    chunks = charger_chunks(FICHIER_CHUNKS)
    print("Chunks chargés :", len(chunks))

    # 2. Charger le modèle (téléchargé automatiquement la première fois)
    modele = SentenceTransformer(NOM_MODELE)
    print("Dimension des vecteurs :", modele.get_sentence_embedding_dimension())
    print("Longueur max du modèle (tokens) :", modele.max_seq_length)

    # 3. Calculer les vecteurs
    vecteurs = calculer_embeddings(chunks, modele)
    print("Forme de la matrice :", vecteurs.shape)  # (nb_chunks, dimension)

    # 4. Sauvegarder les vecteurs et les chunks (texte + métadonnées)
    np.save(FICHIER_VECTEURS, vecteurs)
    with open(FICHIER_METADATA, "w", encoding="utf-8") as fichier:
        json.dump(chunks, fichier, ensure_ascii=False)

    print("Vecteurs enregistrés dans", FICHIER_VECTEURS)