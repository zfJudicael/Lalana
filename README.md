# Lalana

Assistant conversationnel dédié au **code de la route malgache** (loi n° 2017-002) et à la préparation du permis de conduire.

Selon la question, l'agent choisit automatiquement où chercher la réponse :
- **RAG** : recherche dans la loi n° 2017-002 avec citation des articles ;
- **MCP** : appel d'outils externes (météo à Madagascar, calcul de distance d'arrêt / vitesse max) ;
- **Hybride** : combinaison des deux (ex. *« Quelle est la limite en ville et ma distance d'arrêt sous la pluie à 80 km/h ? »*).

---

## Structure du projet

```text
.
├── backend/       # API FastAPI, graph LangGraph et RAG (Chroma + BAAI/bge-m3)
├── mcp_server/    # Serveur FastMCP indépendant (météo Open-Meteo & freinage)
└── frontend/      # Interface web Vue 3
```

---

## Prérequis

- **Python** 3.13+
- **Node.js** 22+
- Un fournisseur LLM configuré dans `backend/app/.env` (Groq, OpenRouter ou Ollama)

---

## Lancement rapide

### 1. Configuration

Créez les fichiers `.env` à partir des exemples fournis :

```bash
cp backend/app/env.example.tx backend/app/.env
cp frontend/env.example.txt frontend/.env
```

Renseignez ensuite `LLM_PROVIDER`, `LLM_MODEL`, `LLM_BASE_URL` et `LLM_API_KEY` dans `backend/app/.env`.

### 2. Démarrer les 3 services

Ouvrez trois terminaux à la racine du dépôt :

**Terminal 1 — Serveur MCP** (port `8001`) :
```bash
cd mcp_server
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
fastmcp dev apps src/server.py --mcp-port 8001
```

**Terminal 2 — Backend API** (port `8000`) :
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Optionnel : reconstruire l'index Chroma si besoin
python -m app.scripts.ingest

fastapi dev app/main.py
```

**Terminal 3 — Frontend** (port `5173`) :
```bash
cd frontend
npm install
npm run dev
```

L'interface est accessible sur `http://localhost:5173` (et la documentation Swagger de l'API sur `http://localhost:8000/docs`).

---

## Fonctionnement

### Routage LangGraph (`backend/app/graph/chat.py`)

À chaque message, le nœud `analyze` oriente la demande vers l'une des 4 routes :
- `chitchat` : salutations et questions sur Lalana ;
- `rag` : recherche vectorielle dans Chroma (avec seuil de distance) puis réponse fondée sur les extraits ;
- `mcp` : boucle d'appels d'outils vers le serveur MCP ;
- `hybrid` : récupération des articles de loi suivie de l'agent avec outils MCP.

La décision de routage et les appels d'outils sont journalisés dans le logger `lalana.graph`. Les conversations et messages sont stockés en SQLite (`backend/app/data/db.sqlite` et `checkpoints.sqlite`).

### Fonctions MCP appelées par le graph (`mcp_server/src/server.py`)

Sur les routes `mcp` et `hybrid`, le nœud `agent_tools` découvre automatiquement via `list_tools()` les 4 outils suivants et laisse le LLM choisir lequel appeler :

- `stopping_distance(speed_kmh, surface="sec", reaction_time_s=1.0)` — calcule les distances de réaction, de freinage et d'arrêt (`sec`, `mouille`, `gravier`, `boue`).
- `max_safe_speed(available_distance_m, surface="sec", reaction_time_s=1.0)` — calcule la vitesse maximale (km/h) pour s'arrêter sur une distance donnée.
- `get_madagascar_weather(city="Antananarivo")` — retourne la météo actuelle d'une ville de Madagascar (Open-Meteo).
- `get_madagascar_forecast(city="Antananarivo", days=3)` — retourne les prévisions météo sur 1 à 7 jours pour une ville de Madagascar.

*(Le serveur MCP expose aussi la ressource `lalana://braking/surfaces` et le prompt `driving_safety_briefing` pour les clients MCP compatibles.)*

---

## Endpoints API principaux

- `POST /conversations` — crée une conversation (`{"message": "..."}`)
- `GET /conversations` — liste les conversations
- `GET /conversations/{conv_id}/messages` — récupère l'historique d'une conversation
- `POST /conversations/{conv_id}` — envoie un message (`{"message": "..."}`) et renvoie la réponse avec ses `sources`
- `DELETE /conversations/{conv_id}` — supprime une conversation et ses checkpoints

---

## Choix techniques

- **FastAPI** : API asynchrone et typée (Pydantic), adaptée aux appels async vers LangGraph et MCP.
- **LangGraph + `AsyncSqliteSaver`** : modélise explicitement les 4 routes (`chitchat`, `rag`, `mcp`, `hybrid`) avec un routage lisible et une mémoire de conversation persistée par `thread_id`.
- **Chroma + `BAAI/bge-m3`** : stockage vectoriel local simple à embarquer et embeddings multilingues exécutés localement sur CPU.
- **FastMCP (`streamable-http` / `stdio`)** : expose outils (Open-Meteo sans clé API + calculs de freinage), ressource et prompt dans un service indépendant du backend.
- **LangChain (`ChatGroq` / `ChatOpenRouter`)** : permet de changer de modèle ou de fournisseur LLM sans toucher au graph.
- **SQLite + SQLAlchemy** : zéro infrastructure pour le développement, tout en restant portable vers PostgreSQL.
- **Vue 3 + Pinia + Axios** : interface réactive légère pour le chat et l'historique des conversations.

---

## Limites connues

- **Corpus limité** : seule la loi n° 2017-002 est indexée (hors décrets et arrêtés complémentaires).
- **Freinage théorique** : les calculs reposent sur des coefficients d'adhérence fixes (sans prise en compte de la pente, des pneus ou de la charge).
- **Pas de streaming ni d'authentification** : les réponses sont renvoyées en bloc et le projet est prévu pour un usage local/développement.
