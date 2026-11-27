# Système RAG – Codeurs en Seine 2026

## 1. Présentation du projet

Ce projet consiste à concevoir et à développer un système de **Retrieval-Augmented Generation (RAG)** permettant de répondre à des questions en langage naturel concernant l'événement Codeurs en Seine 2026.

Le système exploite les informations disponibles sur le site web de l'événement. Il récupère les pages pertinentes, extrait leur contenu textuel, puis utilise des techniques de recherche sémantique et un modèle de langage (LLM) pour générer des réponses contextualisées.

Chaque réponse est accompagnée de l'URL de la page source afin de permettre à l'utilisateur de consulter et de vérifier l'information.

## 2. Objectifs du projet

Les principaux objectifs sont :

- Automatiser la collecte des pages web relatives à Codeurs en Seine 2026.
- Extraire et nettoyer le contenu textuel des pages.
- Découper les documents en segments de texte (*chunks*).
- Transformer les segments en représentations vectorielles (*embeddings*).
- Retrouver les informations les plus pertinentes à partir d'une question utilisateur.
- Générer des réponses en langage naturel à l'aide d'un LLM.
- Fournir les URLs des sources utilisées pour garantir la traçabilité des réponses(sous forme d'interface)

## 3. Architecture et fonctionnement

Le système est organisé en deux grandes phases.

### Phase 1 : Préparation et indexation des données

**1. Web Crawling**

Exploration du site web Codeurs en Seine 2026 afin de découvrir et de récupérer les URLs des pages disponibles.

**2. Extraction et nettoyage**

Téléchargement des pages HTML, extraction du contenu textuel utile et suppression des éléments non pertinents.

**3. Chunking**

Découpage des documents en segments de texte de taille adaptée afin de faciliter leur traitement et leur recherche.

**4. Génération des embeddings**

Transformation de chaque segment de texte en vecteur numérique à l'aide du modèle d'embedding E5.

### Phase 2 : Recherche et génération des réponses

**5. Retrieval – Recherche sémantique**

Lorsqu'un utilisateur pose une question, celle-ci est transformée en vecteur. Le système compare ce vecteur aux embeddings des chunks à l'aide de la similarité cosinus afin d'identifier les informations les plus pertinentes.

**6. Génération de la réponse**

Les quatre extraits les plus pertinents, accompagnés de leurs URLs, sont transmis au modèle Gemini dans un prompt lui demandant de répondre uniquement à partir du contexte fourni.

Le système retourne ensuite une réponse en langage naturel accompagnée de sa source.

## 4. Résultats du traitement des données

| Élément | Résultat |
|---|---:|
| Pages web collectées | 37 |
| Segments de texte générés | 94 |
| Taille des chunks | 800 caractères |
| Dimensions des embeddings | 768 |
| Extraits récupérés par recherche | 4 |

## 5. Technologies et outils utilisés

- **Python** : langage principal de développement.
- **Requests** : récupération des pages web.
- **BeautifulSoup** : analyse du HTML et extraction du texte.
- **E5** : génération des représentations vectorielles.
- **NumPy** : manipulation et stockage des vecteurs.
- **Similarité cosinus** : mesure de la proximité entre les vecteurs.
- **Gemini API** : génération des réponses à partir du contexte récupéré.

## 6. Structure du projet

```text
RAG-Codeurs-en-Seine-2026/
│
├── chunking.py
├── extraire_contenu2.py
├── embedding.py
├── retrieval.py
├── rag.py
├── interface.py
├── main2.py
├── test_retrieval.py
│
├── urls.txt
├── documents2.jsonl
├── chunks.jsonl
├── chunks_metadata.json
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 7. Installation et configuration

### Cloner le dépôt

```bash
git clone https://github.com/malak-fet/RAG-Codeurs-en-Seine-2026.git
```

### Accéder au répertoire du projet

```bash
cd RAG-Codeurs-en-Seine-2026
```

### Créer un environnement virtuel

```bash
python -m venv .venv
```

### Activer l'environnement sous Windows

```bash
.venv\Scripts\activate
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

### Configuration de la clé API

Configurer la clé API Gemini dans l'environnement prévu par l'application.

Pour des raisons de sécurité, la clé API n'est pas incluse dans ce code.
Vous devez définir la variable d'environnement GEMINI_API_KEY dans votre terminal avant de lancer le projet :

Sur Windows (PowerShell) :
$env:GEMINI_API_KEY="votre_cle_api_ici"

Sur Mac/Linux :
export GEMINI_API_KEY="votre_cle_api_ici"

## 8. Exécution du projet

 Lancement de l'interface
Une fois la clé configurée, lancez l'application web :
streamlit run interface.py

L'interface s'ouvrira automatiquement dans votre navigateur sur http://localhost:8501.

```bash
python main2.py
```

## 9. Exemple d'utilisation

**Question utilisateur :**

Où se déroule l'événement Codeurs en Seine 2026 ?

**Réponse générée :**

L'événement se déroule au Kindarena de Rouen.

**Source :** l'URL de la page web contenant cette information est fournie avec la réponse.

## 10. Fonctionnalités principales

- Collecte automatisée des informations depuis un site web.
- Extraction et prétraitement des données textuelles.
- Découpage des documents en segments.
- Recherche sémantique basée sur les embeddings.
- Génération de réponses contextualisées avec un LLM.
- Attribution des sources pour assurer la traçabilité des informations.

## 11. Perspectives d'amélioration

Plusieurs améliorations peuvent être envisagées :

- Comparer différentes stratégies de chunking.
- Évaluer et améliorer la pertinence des résultats de recherche.
- Optimiser la sélection des extraits transmis au LLM.
- Étendre la collecte à d'autres pages et sources web.
- Améliorer la précision et la fiabilité des réponses générées.

---

**Réalisé par :** Malak Fettouhi

**Projet :** Système de génération augmentée par récupération (RAG)

**Source des données :** Codeurs en Seine 2026
