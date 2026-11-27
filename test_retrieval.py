from retrieval import rechercher, chunks, chemin,PENALITE_TALKS

def urls_uniques(resultats):
    vues, urls = set(), []
    for i, _ in resultats:
        u = chemin(chunks[i]["metadata"]["url"])
        if u not in vues:
            vues.add(u)
            urls.append(u)
    return urls

def correspond(url, attendues):
    return any(url == a or (a.endswith("*") and url.startswith(a[:-1])) for a in attendues)

tests = [
    ("Où se déroule l'événement ?", {"/2026", "/2026/infos"}),
    ("Quand a lieu Codeurs en Seine ?", {"/2026"}),
    ("Quels sont les thèmes des conférences ?", {"/2026/programme"}),
    ("Est-ce que l'événement est gratuit ?", {"/2026/inscription"}),
    ("Combien coûte l'entrée ?", {"/2026/inscription"}),
    ("Quel est le lieu exact de la conférence ?", {"/2026", "/2026/infos"}),
    ("Qui sont les intervenants ?", {"/2026/programme", "/2026/programme/*"}),
    ("Quel est le programme du jour 1 ?", {"/2026/programme"}),
    ("Comment s'inscrire à l'événement ?", {"/2026/inscription"}),
    ("Comment contacter les organisateurs ?", {"/2026/kit-de-presse", "/2026/organisateurs"}),
    ("Y a-t-il des ateliers pratiques ?", {"/2026/programme", "/2026/programme/atelier-*"}),
]

if __name__ == "__main__":
    hit1 = hit3 = 0
    for question, attendues in tests:
        resultats = rechercher(question, k=10)
        urls = urls_uniques(resultats)[:3]
        h1 = correspond(urls[0], attendues)
        h3 = any(correspond(u, attendues) for u in urls)
        hit1 += h1
        hit3 += h3
        etat = "OK1 " if h1 else "OK3 " if h3 else "RATE"
        print(f"{etat} | {question}")
        print("       ", urls)

    print(f"\nPénalité talks : {PENALITE_TALKS}")
    print(f"hit@1 : {hit1}/{len(tests)} | hit@3 : {hit3}/{len(tests)}")