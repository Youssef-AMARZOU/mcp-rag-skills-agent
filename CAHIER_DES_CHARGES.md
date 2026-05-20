# Cahier des Charges — Système Agentic IA Local (MCP + RAG + Skills)

## 1. Présentation du Projet

### 1.1 Contexte
Développement d'un système agentic IA local, exécuté sur une machine équipée d'un GPU NVIDIA RTX 3050 (4 Go VRAM), 16 Go RAM, processeur Intel, stockage SSD 512 Go. L'objectif est de créer un assistant intelligent capable de comprendre, rechercher, et exécuter des actions de manière autonome — sans dépendance cloud.

### 1.2 Objectifs
- Concevoir une architecture modulaire à 3 couches (MCP, RAG, Skills)
- Assurer un fonctionnement 100% local et hors ligne
- Optimiser les performances pour RTX 3050 / 16 Go RAM
- Fournir une interface utilisateur intuitive
- Permettre l'extension via des plugins et skills personnalisés

### 1.3 Public Cible
- Ingénieurs et techniciens industriels
- Analystes de données
- Équipes maintenance et production
- Utilisateurs avancés souhaitant un assistant IA local

---

## 2. Spécifications Fonctionnelles

### 2.1 Module LLM (Moteur de Raisonnement)

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| LLM-01 | Exécution de modèles de langage locaux via Ollama | Haute |
| LLM-02 | Support des modèles 7B-8B (Llama 3.1, Mistral, Qwen 2.5) | Haute |
| LLM-03 | Quantification Q4_K_M / Q5_K_M pour optimisation VRAM | Haute |
| LLM-04 | Gestion du contexte (8K-32K tokens) | Moyenne |
| LLM-05 | Streaming des réponses en temps réel | Haute |
| LLM-06 | Commutation dynamique entre modèles | Basse |
| LLM-07 | Template de prompts paramétrable | Moyenne |

### 2.2 Module RAG (Base de Connaissances)

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| RAG-01 | Ingestion de documents (PDF, DOCX, TXT, HTML, MD) | Haute |
| RAG-02 | Découpage intelligent en chunks (512 tokens) | Haute |
| RAG-03 | Génération d'embeddings (all-MiniLM-L6-v2) | Haute |
| RAG-04 | Stockage vectoriel ChromaDB persistant | Haute |
| RAG-05 | Recherche sémantique top-k avec score de similarité | Haute |
| RAG-06 | Reranking MMR (Maximal Marginal Relevance) | Moyenne |
| RAG-07 | Mise à jour incrémentale de l'index | Moyenne |
| RAG-08 | Suppression sélective de documents | Basse |
| RAG-09 | Mode hybride (keyword + sémantique) | Basse |

### 2.3 Module MCP (Connectivité)

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| MCP-01 | Serveur MCP File System (lecture/écriture fichiers) | Haute |
| MCP-02 | Serveur MCP SQLite (requêtes base de données) | Haute |
| MCP-03 | Serveur MCP Git (versioning, commit, diff) | Moyenne |
| MCP-04 | Serveur MCP OPC UA (acquisition données industrielles) | Moyenne |
| MCP-05 | Serveur MCP Modbus TCP/IP | Moyenne |
| MCP-06 | Client MCP avec découverte automatique des serveurs | Haute |
| MCP-07 | Gestion du cycle de vie des serveurs (start/stop) | Haute |
| MCP-08 | Journalisation des appels MCP | Moyenne |

### 2.4 Module Skills (Exécution)

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| SKL-01 | Exécution Python sandboxée (RestrictedPython) | Haute |
| SKL-02 | Analyse de données (pandas, numpy) | Haute |
| SKL-03 | Génération de visualisations (matplotlib, seaborn) | Haute |
| SKL-04 | Création de rapports Word/Excel/PDF | Haute |
| SKL-05 | Requêtes SQL paramétrées | Haute |
| SKL-06 | Registre centralisé des skills (YAML) | Haute |
| SKL-07 | Timeout configurable par skill | Haute |
| SKL-08 | Chaînage de skills (workflows multi-étapes) | Moyenne |
| SKL-09 | Skills personnalisés par l'utilisateur | Moyenne |

### 2.5 Orchestrateur

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| ORC-01 | Classification d'intention (question / action / fetch) | Haute |
| ORC-02 | Routage intelligent vers le(s) module(s) approprié(s) | Haute |
| ORC-03 | Agrégation des résultats multi-sources | Haute |
| ORC-04 | Gestion des erreurs et fallbacks | Haute |
| ORC-05 | Mémoire de session (conversation context) | Moyenne |
| ORC-06 | Planification de tâches complexes (ReAct pattern) | Moyenne |

### 2.6 Interface Utilisateur

| ID | Fonctionnalité | Priorité |
|----|---------------|----------|
| UI-01 | Chat interactif avec historique | Haute |
| UI-02 | Upload de documents pour RAG | Haute |
| UI-03 | Affichage des sources RAG (citations) | Haute |
| UI-04 | Téléchargement des rapports générés | Haute |
| UI-05 | Configuration des paramètres LLM (modèle, température) | Moyenne |
| UI-06 | Visualisation des logs et performances | Basse |
| UI-07 | Mode sombre / clair | Basse |

---

## 3. Spécifications Techniques

### 3.1 Stack Logicielle

| Composant | Technologie | Version |
|-----------|------------|---------|
| Langage | Python | 3.11+ |
| LLM Server | Ollama | Latest |
| Vector DB | ChromaDB | 0.5+ |
| Framework RAG | LangChain | 0.3+ |
| Embeddings | sentence-transformers | 2.x |
| UI | Streamlit | 1.35+ |
| API | FastAPI | 0.115+ |
| OPC UA | asyncua | 1.1+ |
| Modbus | pymodbus | 3.7+ |
| Sandbox | RestrictedPython | 7.x |

### 3.2 Contraintes Matérielles

| Ressource | Disponible | Utilisation Max |
|-----------|-----------|-----------------|
| GPU VRAM | 4 Go (RTX 3050) | 3.5 Go (réserve 0.5 Go) |
| RAM | 16 Go | 12 Go (réserve 4 Go pour OS) |
| Stockage | 512 Go SSD | 10 Go pour projet + modèles |
| CPU | Intel (x86-64) | Usage modéré |

### 3.3 Contraintes Logicielles

| Contrainte | Description |
|-----------|-------------|
| Localisation | 100% local, zéro appel cloud |
| Hors ligne | Fonctionnement sans connexion internet |
| Windows | Compatible Windows 10/11 |
| GPUs | NVIDIA CUDA 12.x obligatoire |
| Portabilité | Installation sans admin (user-level) |

### 3.4 Sécurité

| ID | Exigence | Priorité |
|----|---------|----------|
| SEC-01 | Sandboxing de l'exécution Python (RestrictedPython) | Haute |
| SEC-02 | Limitation des permissions fichiers (whitelist de dossiers) | Haute |
| SEC-03 | Timeout automatique des skills (30s par défaut) | Haute |
| SEC-04 | Validation des entrées utilisateur | Moyenne |
| SEC-05 | Audit log de toutes les actions | Moyenne |
| SEC-06 | Chiffrement de la base vectorielle (optionnel) | Basse |

---

## 4. Architecture de Données

### 4.1 Schéma ChromaDB

```
Collection: documents
├── id: str (UUID)
├── content: str (chunk de document)
├── metadata: dict
│   ├── source: str (chemin fichier)
│   ├── page: int (numéro page)
│   ├── chunk_index: int
│   └── timestamp: datetime
└── embedding: vector (384 or 768 dim)
```

### 4.2 Schéma SQLite (MCP)

```
Table: sessions
├── id: INTEGER PRIMARY KEY
├── session_id: TEXT UNIQUE
├── created_at: TIMESTAMP
└── metadata: JSON

Table: conversation_history
├── id: INTEGER PRIMARY KEY
├── session_id: TEXT REFERENCES sessions(session_id)
├── role: TEXT (user/assistant/system)
├── content: TEXT
├── timestamp: TIMESTAMP
└── metadata: JSON

Table: skills_log
├── id: INTEGER PRIMARY KEY
├── session_id: TEXT
├── skill_name: TEXT
├── input: TEXT
├── output: TEXT
├── duration_ms: INTEGER
├── success: BOOLEAN
└── timestamp: TIMESTAMP
```

---

## 5. Phases et Planning

### Phase 1 — Fondation (Semaine 1-3)
- [x] Mise en place de l'environnement Python
- [x] Installation et configuration d'Ollama
- [x] Téléchargement et test du modèle (Llama 3.1 8B)
- [ ] Client LLM de base (OllamaClient)
- [ ] Pipeline RAG minimal (ingestion + retrieval)
- [ ] Interface Streamlit de base (chat simple)

**Livrables**: Client LLM fonctionnel, RAG basique, chat UI

### Phase 2 — MCP & Skills (Semaine 4-6)
- [ ] Serveur MCP File System
- [ ] Serveur MCP SQLite
- [ ] Client MCP générique
- [ ] Registre de skills
- [ ] Exécuteur Python sandboxé
- [ ] Skill analyse de données

**Livrables**: MCP fonctionnel, 3 skills de base

### Phase 3 — Orchestration (Semaine 7-8)
- [ ] Moteur de classification d'intention
- [ ] Routeur vers RAG / MCP / Skills
- [ ] Agrégation des résultats
- [ ] Gestion des erreurs
- [ ] Tests d'intégration

**Livrables**: Orchestrateur fonctionnel, tests passants

### Phase 4 — Industriel (Semaine 9-10)
- [ ] Serveur MCP OPC UA
- [ ] Serveur MCP Modbus
- [ ] Skill OEE Calculator
- [ ] Skill Report Generator (Word/PDF)
- [ ] Optimization performances RTX 3050

**Livrables**: Connectivité industrielle, rapports automatisés

### Phase 5 — Polissage (Semaine 11-12)
- [ ] Interface avancée (paramètres, logs, dark mode)
- [ ] Documentation complète
- [ ] Tests de charge
- [ ] Packaging (installateur Windows)
- [ ] Guide utilisateur

**Livrables**: Version 1.0 stable, documentation, installer

---

## 6. Métriques de Succès

| Métrique | Cible |
|---------|-------|
| Latence réponse LLM | < 5s (8B, Q4, 2048 tokens) |
| Temps retrieval RAG | < 1s (10K documents) |
| Précision retrieval RAG | > 85% top-5 |
| Temps exécution skill | < 10s (analyse standard) |
| Mémoire GPU max | < 3.5 Go VRAM |
| Mémoire RAM max | < 10 Go |
| Disponibilité hors ligne | 100% |
| Temps démarrage | < 30s |

---

## 7. Risques et Mitigations

| Risque | Impact | Probabilité | Mitigation |
|--------|--------|-------------|------------|
| VRAM insuffisante (8B Q4) | Élevé | Moyenne | Utiliser Q4_K_M, réduire contexte à 4096 |
| Latence élevée | Moyen | Faible | Streaming, cache des réponses fréquentes |
| Hallucination RAG | Élevé | Faible | Sources affichées, seuil de similarité min |
| Crash OPC UA | Moyen | Faible | Timeout, reconnexion automatique |
| Sécurité sandbox | Élevé | Faible | RestrictedPython + whitelist fichiers |

---

## 8. Annexes

### A. Dépendances Python (requirements.txt)

```
# LLM
ollama>=0.4.0

# RAG
chromadb>=0.5.0
langchain>=0.3.0
langchain-community>=0.3.0
sentence-transformers>=2.7.0
pypdf>=5.0.0
python-docx>=1.1.0
pandoc>=2.4

# MCP
asyncua>=1.1.0
pymodbus>=3.7.0
pyserial>=3.5

# Skills
pandas>=2.2.0
numpy>=1.26.0
matplotlib>=3.9.0
seaborn>=0.13.0
openpyxl>=3.1.0
python-pptx>=1.0.0
reportlab>=4.2.0

# Interface
streamlit>=1.35.0
fastapi>=0.115.0
uvicorn>=0.30.0
gradio>=5.0.0

# Utils
pyyaml>=6.0
httpx>=0.28.0
rich>=13.0.0
RestrictedPython>=7.0
```

### B. Modèles Ollama Recommandés

| Modèle | Taille | VRAM | Performance | Usage |
|--------|--------|------|-------------|-------|
| llama3.1:8b | 4.7 GB | ~4.5 GB | Excellent | Général, raisonnement |
| mistral:7b | 4.1 GB | ~4 GB | Très bon | Général, rapide |
| qwen2.5:7b | 4.1 GB | ~4 GB | Excellent | Multilingue, code |
| phi4:14b | 8.9 GB | ~8 GB | Excellent | Nécessite plus VRAM |
| gemma2:9b | 5.5 GB | ~5 GB | Très bon | Instructions |

### C. Optimisations GPU (RTX 3050)

```yaml
# Ollama configuration
OLLAMA_NUM_PARALLEL: 1
OLLAMA_MAX_LOADED_MODELS: 1
OLLAMA_KEEP_ALIVE: 5m

# Model parameters (Modelfile)
PARAMETER num_ctx 8192
PARAMETER num_gpu 99
PARAMETER num_thread 4
PARAMETER num_batch 512
```
