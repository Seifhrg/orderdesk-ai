# OrderDesk AI

> 🇬🇧 [Read in English](README.md)

**Un agent IA opérationnel pour la boîte mail partagée d'un distributeur B2B.**
Il lit les e-mails clients et les bons de commande PDF, répond aux questions produits et politiques commerciales à partir de documents (avec citations), consulte commandes, stocks et factures dans un vrai ERP (Odoo) via des serveurs MCP, et rédige réponses et devis grâce à une équipe d'agents IA. **Un humain valide tout avant que quoi que ce soit ne soit envoyé ou modifié.**

🚧 **Statut : en cours de développement.** Construit étape par étape comme projet d'apprentissage et de portfolio. Voir la [feuille de route](#feuille-de-route).

---

## Pourquoi ce projet

La plupart des démos d'IA s'arrêtent au chatbot. Les entreprises ont besoin de plus difficile : une IA qui fonctionne dans leurs systèmes existants, sur des données imparfaites, en toute sécurité et avec des résultats mesurables.

OrderDesk AI repose sur un scénario réaliste : **Atlas Components** (fictif), distributeur de pièces industrielles qui reçoit environ 400 e-mails par jour en français, anglais et arabe : suivi de commandes, demandes de devis, questions produits, bons de commande en PDF, litiges de facturation. Aujourd'hui, l'équipe y répond à la main en cherchant dans l'ERP et dans les fiches techniques PDF.

**Objectif :** réduire le temps de réponse de plusieurs heures à quelques minutes, sans jamais laisser l'IA envoyer un mauvais prix ou modifier des données seule.

**Critères de réussite :**
- ≥ 70 % des réponses proposées acceptées avec peu ou pas de modifications
- 0 e-mail envoyé ni donnée ERP modifiée sans validation humaine
- Chaque réponse traçable jusqu'à ses sources (documents ou données ERP)

## Ce qu'il fait

1. **Tri** : classe chaque e-mail (type, langue, urgence) et extrait numéros de commande et références produits sous forme de données structurées.
2. **Réponses à partir de documents (RAG)** : les questions produits et commerciales reçoivent une réponse avec citations, ou un « je ne sais pas » honnête.
3. **Actions dans l'ERP** : consulte commandes, stocks et factures dans Odoo ; prépare des devis.
4. **Lecture de documents** : extrait les lignes des bons de commande PDF et scannés.
5. **Humain dans la boucle** : chaque brouillon attend dans une file de validation, avec ses sources et la trace du raisonnement de l'agent.

## Architecture

```
E-mail + PDF ──▶ API d'ingestion ──▶ File ──▶ Tri (petit modèle)
                                                 │
                                    ┌────────────┴────────────┐
                                    ▼                         ▼
                           Workflows fixes            Agent superviseur
                                                    ├─ Agent Commandes    (MCP ERP)
                                                    ├─ Agent Connaissance (MCP RAG)
                                                    ├─ Agent Tarifs       (MCP ERP)
                                                    ├─ Agent Documents    (lecture PDF)
                                                    ├─ Agent Rédacteur
                                                    └─ Agent Relecteur
                                                              │
                                                              ▼
                                       File de validation (humain) ──▶ Envoi / écriture ERP
```

**Choix d'architecture clés** (chacun documenté dans un ADR, dans [`docs/adr/`](docs/adr/)) :
- **Les agents ne font que des brouillons.** Les actions d'écriture n'ont lieu qu'après validation humaine : la frontière de confiance est explicite.
- **Workflows avant agents.** Les cas simples et prévisibles passent par des workflows fixes ; seuls les cas complexes vont à l'équipe d'agents.
- **Serveurs MCP** : l'ERP et la base de connaissances sont exposés comme des outils réutilisables, avec des permissions limitées.
- **Recherche hybride + reranking** pour retrouver les références exactes (ex. `6204-2RS`), pas seulement des textes « similaires ».
- **Développement piloté par l'évaluation** : chaque composant a son jeu de tests ; une baisse de score fait échouer la CI.

## Stack technique (100 % gratuite)

| Domaine | Outils |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic, uv |
| Agents | LangGraph, Model Context Protocol (MCP) |
| Modèles | API Gemini (offre gratuite), Mistral (offre gratuite), Ollama (local) derrière un adaptateur unique |
| Recherche | PostgreSQL + pgvector, recherche hybride, reranking |
| Intégrations | Odoo 19 Community (ERP), Mailpit (boîte mail de test), Redis (file) |
| Frontend | Next.js (interface de validation) |
| Observabilité | Logs JSON structurés, traces Langfuse |
| Qualité | pytest, suite d'évaluation, GitHub Actions |
| Infra | Docker, Docker Compose |

Toutes les données de ce dépôt sont **synthétiques**. Aucune donnée client réelle n'est utilisée.

## Démarrage

> Les instructions seront complétées au fil des étapes.

```bash
git clone https://github.com/<votre-identifiant>/orderdesk-ai.git
cd orderdesk-ai
cp .env.example .env      # ajoutez vos clés API gratuites
make up                   # démarre Postgres, Redis, Odoo, Mailpit
make test                 # tests unitaires
make eval                 # suite d'évaluation
```

## Feuille de route

- [ ] **M1** : environnement Docker, Odoo avec données de démo, ingestion des e-mails, logs structurés
- [ ] **M2** : tri des e-mails avec sorties structurées + premier jeu d'évaluation
- [ ] **M3** : serveur MCP ERP + boucle d'agent écrite à la main (suivi de commande)
- [ ] **M4** : serveur MCP de connaissances + RAG avec citations
- [ ] **M5** : superviseur LangGraph + agents spécialisés + interface de validation + traçage
- [ ] **M6** : bons de commande PDF, agents Tarifs et Relecteur, tests d'injection de prompt
- [ ] **M7** : documentation, vidéo de démo, serveur MCP Odoo en open source

## Résultats

> Complétés à partir de vraies évaluations au fil des étapes.

| Composant | Indicateur | Objectif | Actuel |
| --- | --- | --- | --- |
| Tri | Précision du type | ≥ 90 % | n/d |
| RAG | Recall@5 | ≥ 85 % | n/d |
| Agent | Taux de réussite | ≥ 80 % | n/d |
| Sécurité | Actions sans validation | 0 | n/d |

## Structure du dépôt

```
apps/      api · worker · ui
mcp/       erp_server · knowledge_server · mail_server
agent/     superviseur, spécialistes, prompts (versionnés)
rag/       ingestion, découpage, embeddings, recherche
evals/     jeux de données, évaluateurs, rapports
docs/      adr/ (décisions d'architecture), journal.md
```

## Auteur

**Horrigue Seif** : élève ingénieur en informatique et systèmes d'information, développeur full-stack spécialisé en automatisation par l'IA.

## Licence

MIT
