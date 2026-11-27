import json
import re
from google import genai
from retrieval import rechercher, chunks  # <-- Importe depuis retrieval.py
import time 

client = genai.Client()
MODELE = "gemini-3.6-flash"

def choisir_extraits(question, k_extraits=4, max_par_url=2):
    retenus, compte = [], {}
    for i, _ in rechercher(question, k=20): # On demande 20 candidats
        url = chunks[i]["metadata"]["url"]
        if compte.get(url, 0) >= max_par_url:
            continue
        compte[url] = compte.get(url, 0) + 1
        retenus.append(chunks[i])
        if len(retenus) == k_extraits:
            break
    return retenus

def construire_prompt(question, extraits):
    blocs = "\n\n".join(
        f"[Extrait {n} — {c['metadata']['url']}]\n{c['text']}"
        for n, c in enumerate(extraits, start=1)
    )
    return f"""Tu réponds à des questions sur le site Codeurs en Seine, uniquement à partir des extraits ci-dessous.
N'invente rien. Ne cite que les URLs fournies dans les extraits.

EXTRAITS :
{blocs}

QUESTION : {question}

Réponds avec un JSON valide, et rien d'autre :
{{"reponse": "<réponse concise en français>", "extrait": <numéro de l'extrait qui contient la réponse>, "url": "<url de l'extrait>"}}

Si les extraits ne contiennent pas la réponse, réponds :
{{"reponse": "Je n'ai pas trouvé cette information sur le site.", "extrait": null, "url": null}}"""

def repondre(question):
    extraits = choisir_extraits(question)
    if not extraits:
        return {"reponse": "Je n'ai trouvé aucune page pertinente.", "url": None}

    try:
        response = client.models.generate_content(
            model=MODELE,
            contents=construire_prompt(question, extraits),
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.0,
            )
        )
        texte = response.text.strip()
    except Exception as e:
        return {"reponse": f"Erreur API : {e}", "url": None}

    texte = re.sub(r"^```(?:json)?|```$", "", texte, flags=re.MULTILINE).strip()

    try:
        data = json.loads(texte)
    except json.JSONDecodeError:
        return {"reponse": texte, "url": extraits[0]["metadata"]["url"]}

    n = data.get("extrait")
    url = data.get("url")
    if isinstance(n, int) and 1 <= n <= len(extraits):
        url = extraits[n - 1]["metadata"]["url"]

    return {"reponse": data.get("reponse", ""), "url": url}

if __name__ == "__main__":
    print("Pose ta question sur le site (tape 'quit' pour arrêter).\n")
    while True:
        try:
            question = input("Question : ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"quit", "exit", "q"}:
            break
        if not question:
            continue

        resultat = repondre(question)
        print("\nRéponse :", resultat["reponse"])
        print("Source  :", resultat["url"] or "aucune page trouvée")
        print()