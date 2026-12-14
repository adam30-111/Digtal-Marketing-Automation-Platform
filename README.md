<div align="center">

# 🚀 Digital Marketing Automation Platform
### MarketingOps AI

### Scrape competitors. Write the content. Approve it. Publish it. Qualify the leads. Measure everything.

**A platform where companies book marketing campaigns, built by a team of six as a DEPI graduation project.**

![Status](https://img.shields.io/badge/status-Demo%20Ready%20%2F%20Phase%206%20Complete-brightgreen?style=for-the-badge)
![Team](https://img.shields.io/badge/team-6%20members-blue?style=for-the-badge)
![ASP.NET Core](https://img.shields.io/badge/ASP.NET%20Core-8-512BD4?style=for-the-badge&logo=dotnet&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-main%20database-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-data%20%26%20memory-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-automation-EA4B71?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-chatbot%20state-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-vector%20memory-DC244C?style=for-the-badge)

[Overview](#-overview) · [Architecture](#-architecture) · [Modules](#-the-six-modules) · [Lead Tracking](#-lead-tracking) · [Tech Stack](#-tech-stack) · [Getting Started](#-getting-started) · [Testing](#-verification--testing) · [Roadmap](#-roadmap) · [Team](#-team)

</div>

---

## 💡 Overview

Companies come to the platform and book a marketing campaign. The platform then runs the loop for them: research competitors, write posts, tag them, get them approved, publish, answer the leads that come in, and report what worked.

The project is split into **six modules**, one per team member. The **ASP.NET Core API is the source of truth**: it owns users, brands, campaigns, content, approvals, scheduling, publishing state and audit logs. The n8n workflows act as stateless workers that the API calls through **HMAC-SHA256 signed webhooks**, and they return their results through a signed callback.

Brand voice, campaigns and competitor examples are **scoped per brand**, so one company's data never mixes with another's.

> The platform runs in a safe **Sandbox / Demo mode** by default. Live publishing stays disabled until real credentials are configured, and the interface shows the current mode clearly.

| Step | What happens | Module |
|------|--------------|--------|
| 🔍 **Listen** | Collect competitor data from social media | Scraper |
| ✍️ **Create** | Write posts from trends, add hashtags, review quality, design the visual | Multi-Agent Content System |
| 📣 **Publish** | Schedule, get human approval, post through platform APIs | Auto-Publisher |
| 🧠 **Remember** | Store brand voice and past campaign results, keep data clean | Data Layer |
| 💬 **Convert** | Receive leads, classify them, hand the good ones to sales | Leads Chatbot |
| 📊 **Learn** | Dashboard and reports with suggestions for the next campaign | Analytics |

---

## 🏗 Architecture

```mermaid
flowchart LR
    CO[🏢 Company<br/>books a campaign] --> FE[🖥 Frontend<br/>14 pages]
    FE --> API[⚙️ ASP.NET Core 8 API<br/>auth, approvals, scheduling, publishing]
    API --- DB[(🗄 SQL Server)]

    subgraph N[🔄 n8n Orchestration]
        direction TB
        N1[WF-01<br/>Competitor Intelligence]
        N2[WF-02<br/>Content: 4 Agents]
        N3[WF-03<br/>SEO + Approval Review]
        N4[WF-04 / WF-05<br/>Publishing notify + execute]
        N5[WF-09<br/>Leads Chatbot]
        N6[WF-06<br/>Analytics + AI Report]
    end

    API <-->|HMAC-signed webhook + callback| N
    API <-->|ingest + retrieve| DM[(🧠 Data & Memory<br/>FastAPI + Qdrant + SQLite cache)]

    N4 -->|Facebook · Instagram · LinkedIn · Threads · Telegram| SOC[📣 Social platforms]
    SOC -->|messages and leads| N5
    N5 -->|qualified leads| API
    API -->|handoff| SALES[👤 Sales team]
    N6 -->|daily / weekly report| M[📧 Marketing manager]
```

The loop closes at the Data & Memory layer: what the analytics module learns feeds back into the memory that the content agents read next time.

---

## 🧩 The Six Modules

### 1️⃣ Competitor Web Scraper 🔍
Pulls competitor data from social media so the content agents have real trends to work from.

- **Workflow:** `WF-01` (`competitors.scrape`, `competitor-insights`), runs on a schedule or on demand
- Collects posts, engagement, posting times and hashtags from competitor pages
- Does the **first cleaning pass**: unifies fields and formats into structured records
- Returns results to the ASP.NET API through the signed callback
- Respects platform terms and rate limits

### 2️⃣ Multi-Agent Content System ✍️
**Four AI agents** with strict, separate jobs (`WF-02`, `content.generate`):

| Agent | Role | Does | Does not |
|-------|------|------|----------|
| **Agent 1** | ✍️ Copywriter | Writes the text of a post based on current trends | Pick hashtags |
| **Agent 2** | 🏷 SEO & Hashtags | Adds the right hashtags and keywords | Rewrite the copy |
| **Agent 3** | ✅ Reviewer / Quality Gate | Checks the content against the brand identity and the campaign goal, then approves or rejects it | Publish |
| **Agent 4** | 🎨 Visual Designer | Engineers the image prompt and generates the campaign image, followed by a visual review gate | Write the post text |

Approved content lands in `PENDING_APPROVAL` in the platform, where a human still decides. `WF-03` (`seo.review`, `approval.review`) prepares the SEO and approval reviews.

### 3️⃣ Auto-Publisher 📣
Gets approved content out the door, with a human in the loop.

- 🗓 **Schedule:** the platform schedules posts and tracks every job through a publishing state machine
- 🙋 **Approval:** a person approves each post in the **Approvals** page before anything goes live (human-in-the-loop)
- ❌ **Rejection:** rejected content is marked `rejected` with a reason and stops there
- 🔌 **Channels:** **Facebook, Instagram, LinkedIn, Threads and Telegram**
- 🚀 **Live publishing:** `WF-05` (`publishing.execute`) publishes to **Facebook Pages and Instagram**. The platform stays in **Sandbox mode** until live credentials are enabled
- 🔔 **Outcomes:** `WF-04` (`publishing.notify`) receives and reports publishing outcomes

### 4️⃣ Data Layer 🧠
The memory of the whole platform, now a live **FastAPI microservice** (`data-memory/`) that evolved from the initial Jupyter notebook.

- 🗄 **Qdrant** vector database for semantic retrieval of brand voice, campaigns and competitor examples
- ⚡ **SQLite** processing and deduplication cache
- 🔤 **Sentence Transformers** embeddings
- 🧹 **4-layer deduplication:** URL, account-scoped hash, fuzzy match and semantic match
- Normalization, feature engineering and validation before anything is stored

### 5️⃣ Leads Chatbot 💬
Manages the leads that arrive from posts (`WF-09`: `leads.analyze`, `website-chat`).

- Receives messages from the connected channels and the website chat
- **Gemini** analyses each message, and **Claude** writes the reply
- Conversation state and the message outbox are stored in **PostgreSQL**
- **Classifies** every lead as `Qualified` or `Unqualified`
- **Hands important leads to the sales team** right away

### 6️⃣ Campaign Analytics 📊
Closes the loop (`WF-06`, `analytics.report`).

- Collects results: **Engagement Rate**, **Clicks**, **Conversions**
- 📈 An **interactive dashboard** and analytics page show campaign performance and the most successful posts
- 📨 An **AI report** with suggestions for the next posts is sent to the marketing manager

---

## 🔗 Lead Tracking

A post does not create a lead by itself. The person taps a link in the post and sends a pre-filled message to the chatbot.

> **Status:** automatic injection of the `POST_CODE` tracking link (`wa.me` / `t.me`) into post bodies is **planned for the live-channel rollout**. It is not active in the current build.

The planned flow:

1. Each piece of content gets a unique `POST_CODE` before publishing.
2. The publisher adds a link containing that code to the end of the post.
3. The person taps it, the chat opens with the message ready, and they send it.
4. The chatbot reads the code, asks its questions and classifies the lead.

| Link type | Format |
|-----------|--------|
| WhatsApp | `https://wa.me/<number>?text=...<POST_CODE>` |
| Telegram | `https://t.me/<bot>?start=<POST_CODE>` |

---

## 🛠 Tech Stack

| Layer | Tools |
|-------|-------|
| **Core backend** | C# / ASP.NET Core 8 Web API, Entity Framework Core, **Microsoft SQL Server**, 24 controllers, HMAC-SHA256 signed webhook bridge, rate limiting, security headers |
| **Frontend** | HTML5, CSS3, Vanilla ES6+ JavaScript, **14 interactive pages**: `dashboard`, `competitors`, `content-studio`, `reviews`, `approvals`, `publishing`, `publishing-studio`, `posts`, `leads`, `conversations`, `analytics`, `channels`, `data-memory`, `settings` |
| **Data & Memory** | Python **FastAPI**, SQLite cache, **Qdrant**, Sentence Transformers, 4-layer deduplication |
| **Orchestration** | n8n, 7 workflows in `n8n-exports/` |
| **AI** | Google Gemini (agents and lead analysis), Anthropic Claude (chatbot replies), image generation |
| **Chatbot state** | PostgreSQL |
| **Publishing and channels** | Facebook Pages, Instagram, LinkedIn, Threads, Telegram, WhatsApp |

### n8n workflows

| Workflow | Purpose | Endpoints |
|----------|---------|-----------|
| `WF-01` | Competitor Intelligence | `competitors.scrape`, `competitor-insights` |
| `WF-02` | Multi-Agent Content System (4 agents + visual review gate) | `content.generate` |
| `WF-03` | SEO & Human Approval Review | `seo.review`, `approval.review` |
| `WF-04` | Publishing Dispatcher / Notifications | `publishing.notify` |
| `WF-05` | Publishing Execute (live: Facebook Pages and Instagram) | `publishing.execute` |
| `WF-06` | Campaign Analytics & AI Report | `analytics.report` |
| `WF-09` | Leads Chatbot (Gemini analysis, Claude reply, PostgreSQL state and outbox) | `leads.analyze`, `website-chat` |

---

## 📁 Repository Structure

```text
.
├── backend/                  # ASP.NET Core 8 Web API, tests, scripts
├── frontend/                 # Static web app (14 pages)
├── data-memory/              # FastAPI Data & Memory microservice
├── database/                 # SQL Server scripts and migration notes
├── n8n-exports/              # The 7 n8n workflows (import into n8n)
├── n8n-workflows-original/   # Original workflow exports, kept for reference
├── config-templates/         # *.env.example files (variable names only)
├── scripts/                  # Validation and helper scripts
├── docs/                     # Architecture, contracts, reports, screenshots
└── README.md
```

---

## 🚦 Getting Started

```bash
# 1. Clone
git clone <repo-url>
cd <repo-folder>

# 2. Configuration: copy the templates and fill in your own values
cp config-templates/*.env.example .        # then rename each one to .env as needed
# Main API settings live in backend/src/MarketingOps.Api/appsettings.json

# 3. Data & Memory service (FastAPI + Qdrant)
cd data-memory
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8100
#   or start it with its services: docker compose up -d
cd ..

# 4. Backend API (requires the .NET 8 SDK and SQL Server)
cd backend/src/MarketingOps.Api
dotnet run
cd ../../..

# 5. Frontend (any static server, do not open through file://)
cd frontend
python3 -m http.server 5500
# open http://localhost:5500/index.html

# 6. n8n: import the workflows from n8n-exports/, re-bind your credentials,
#    and keep them inactive until each one is tested
```

### 🔐 Secrets policy

- Never commit tokens or keys (Meta, Telegram, LLM providers, Green API, database passwords, n8n webhook secrets).
- Never paste them in chats, spreadsheets or JSON workflow files.
- Use different secrets for the two directions of the API ↔ n8n bridge (webhook secret and callback secret).
- The owner of an account creates the credential in n8n. Everyone else uses it with **"Can use"** permission and never sees the secret.
- Live publishing stays off (`LivePublishing:Enabled=false`) until credentials are intentionally configured.

---

## 🤝 How the Modules Connect

| From | To | Handoff |
|------|----|---------|
| Frontend | ASP.NET API | Campaign briefs, approvals, schedules |
| ASP.NET API | n8n workflows | HMAC-signed webhook with the run request |
| n8n workflows | ASP.NET API | Signed callback with the result |
| Scraper | Data & Memory | Normalized competitor records |
| Data & Memory | Content Agents | Trends, brand voice, past performance |
| Content Agents | Platform | Approved post text, hashtags and image, in `PENDING_APPROVAL` |
| Platform | Social platforms | Scheduled and approved posts |
| Leads Chatbot | Sales | Qualified leads |
| Publisher + Chatbot | Analytics | Engagement, clicks, conversions, lead counts |
| Analytics | Data & Memory and manager | Insights stored as memory, reports sent out |

---

## ✅ Verification & Testing

| Area | Result |
|------|--------|
| Backend tests (ASP.NET Core) | **446 / 446** passing |
| Data & Memory tests (Python) | **104 / 104** passing |
| Browser end-to-end checks | **7 / 7** passing |
| n8n workflows validated | **7 / 7** |

---

## 🗺 Roadmap

- [x] **Phase 1: Foundations.** Repo, shared database, data format for every handoff
- [x] **Phase 2: Each module works alone.** Every owner ships a working version with test data
- [x] **Phase 3: Wire it together.** Scraper → Data & Memory → Agents → Publisher
- [x] **Phase 4: Close the loop.** Leads chatbot and analytics feed back into memory
- [x] **Phase 5: Polish.** Demo flow, docs, cleanup
- [ ] **Future work: Paid ads.** Budget, targeting and launch through the Meta Marketing API

---

## 👥 Team

| # | Module | Owner |
|---|--------|-------|
| 1 | Competitor Web Scraper | Ahmed Medhat |
| 2 | Multi-Agent Content System | Sufyan Wael |
| 3 | Auto-Publisher | Adam Sameh |
| 4 | Data Layer | Ahmed Ayman |
| 5 | Leads Chatbot | Mohamed Araby |
| 6 | Campaign Analytics | Karim Sherif |

---

## 🌿 Contributing

1. Work in your own module folder and branch (`feature/<module>-<what>`).
2. Keep the handoff format agreed with the neighbouring modules.
3. Open a pull request and get one review before merging to `main`.

---

<div align="center">

**Built by a team of six, one module each. 💪**

</div>
