# Multi-Tenant GTM RAG System

A production-ready, multi-tenant Retrieval-Augmented Generation (RAG) backend designed specifically for Go-To-Market (GTM) agencies and B2B sales teams. 

This system acts as an "AI Brain" that sits between your lead enrichment tools (like Clay or Apollo) and your sending tools (like Instantly or Smartlead). It automatically scrapes buying signals, retrieves client-specific playbooks, and uses Claude to write hyper-personalized outreach.

##  Why this exists
Most AI outbound tools charge exorbitant per-credit fees and trap your data. This template is designed to be **100% free to host and run** (you only pay ~$0.003 per generation to Anthropic). 

It is fully open-source. Fork it, build on top of it, and own your infrastructure.

##  Tech Stack (100% Open Source/Free)
* **API Framework:** FastAPI (Python)
* **Vector Database:** Qdrant (Self-hosted via Docker)
* **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2` (Runs locally, $0 cost)
* **LLM:** Claude API (`claude-3-5-sonnet`)
* **Relational Database:** SQLite (Easily upgradable to Postgres)
* **Background Jobs:** APScheduler (In-process cron jobs)
* **Signal Scraping:** Beautifulsoup4 & Feedparser (Free LinkedIn & News scraping)

##  Features
* **Strict Multi-Tenancy:** Manage 20+ clients in one database. Qdrant payload filters ensure Client A's vectors are completely isolated from Client B.
* **Automated Buying Signals:** Scrapes Google News, TechCrunch, and LinkedIn jobs every 6 hours based on client keywords.
* **Smart Scoring:** Retrieves both Playbook context and Signal context. Signals older than 30 days are automatically decayed in relevance.
* **HITL Dashboard:** Includes a clean, dark-mode Tailwind dashboard to Human-In-The-Loop review, approve, or reject generated emails before they get sent.

---

##  How to Install & Run Locally

### 1. Prerequisites
You need [Docker](https://docs.docker.com/get-docker/) and [Python 3.10+](https://www.python.org/downloads/) installed.

### 2. Clone and Setup
```bash
git clone https://github.com/yourusername/gtm-rag.git
cd gtm-rag

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # (On Windows: venv\Scripts\activate)

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables
Copy the example environment file:
```bash
cp .env.example .env
```
Edit `.env` and add your `ANTHROPIC_API_KEY`.

### 4. Start the Infrastructure
Start the Qdrant Vector Database in the background:
```bash
docker-compose up -d qdrant
```

### 5. Start the API Engine
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

##  How to use the Workflow

1. **Onboard a Client:** POST their ICP, personas, and messaging guidelines to `/clients/{client_id}/onboard`.
2. **Add Prospects:** POST a list of enriched prospects from Clay to `/clients/{client_id}/prospects/bulk`.
3. **Generate:** POST to `/generate`. The engine retrieves playbooks and recent scraped signals, then writes the email.
4. **Approve:** Open `http://localhost:8000/dashboard` in your browser to review and approve the emails.

##  Building on top of this
* **Connect Instantly/Smartlead:** Edit the `output_handler()` function in `dashboard/router.py` to push approved emails directly to your sending sequences.
* **Upgrade the DB:** If you scale past SQLite, simply swap the connection string in `db/database.py` to a PostgreSQL URL.
* **Add more Signal Scrapers:** Add new API integrations (like Apollo or Crunchbase Pro) in `modules/signals/sources.py`.
#
