<div align="center">

# 🚀 AI Marketing Platform

### Scrape competitors. Write the content. Approve it. Publish it. Qualify the leads. Measure everything.

**A platform where companies book marketing campaigns, built by a team of six.**

![Status](https://img.shields.io/badge/status-in%20development-orange?style=for-the-badge)
![Team](https://img.shields.io/badge/team-6%20members-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-automation-EA4B71?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-data-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-vector%20memory-DC244C?style=for-the-badge)

[Overview](#-overview) · [Architecture](#-architecture) · [Modules](#-the-six-modules) · [Lead Tracking](#-lead-tracking) · [Tech Stack](#-tech-stack) · [Getting Started](#-getting-started) · [Roadmap](#-roadmap) · [Team](#-team)

</div>

---

## 💡 Overview

Companies come to the platform and book a marketing campaign. The platform then runs the loop for them: research competitors, write posts, tag them, get them approved, publish, answer the leads that come in, and report what worked.

The project is split into **six independent modules**, one per team member. Each module has a clear input and output, so the pieces can be built in parallel and wired together through shared storage and webhooks.

Every record carries a `company_id` and a `campaign_id`, so one company's brand voice, content and leads never mix with another's.

| Step | What happens | Module |
|------|--------------|--------|
| 🔍 **Listen** | Collect competitor data from social media | Scraper |
| ✍️ **Create** | Write posts from trends, add hashtags, review quality | Multi-Agent Content System |
| 📣 **Publish** | Schedule, get human approval, post through platform APIs | Auto-Publisher |
| 🧠 **Remember** | Store brand voice and past campaign results, keep data clean | Data Layer |
| 💬 **Convert** | Receive leads, classify them, hand the good ones to sales | Leads Chatbot |
| 📊 **Learn** | Dashboard and reports with suggestions for the next campaign | Analytics |

---

## 🏗 Architecture

```mermaid
flowchart LR
    CO[🏢 Company<br/>books a campaign] --> D
    A[🔍 1. Competitor Scraper] -->|normalized competitor data| D[(🧠 4. Data Layer<br/>PostgreSQL + Qdrant)]
    D -->|trends + brand voice| B

    subgraph B[✍️ 2. Multi-Agent Content System]
        direction TB
        B1[Agent 1<br/>Copywriter] --> B2[Agent 2<br/>SEO & Hashtags] --> B3[Agent 3<br/>Reviewer / Quality Gate]
    end

    B -->|approved content| C
    B -->|rejected| R[❌ Marked rejected<br/>in the sheet]

    subgraph C[📣 3. Auto-Publisher]
        direction TB
        C1[Schedule<br/>Google Sheets / Airtable] --> C2[Human approval<br/>Slack / Telegram] --> C3[Publish via APIs<br/>LinkedIn · Facebook]
    end

    C2 -->|rejected| R
    C -->|posts with lead link| E[💬 5. Leads Chatbot<br/>WhatsApp / Telegram]
    E -->|qualified leads| S[(CRM / Google Sheets)]
    S -->|handoff| SALES[👤 Sales team]

    C -->|post_id + engagement| F[📊 6. Analytics<br/>Dashboard + Reports]
    E -->|leads by content_id| F
    F -->|insights| D
    F -->|daily / weekly report| M[📧 Marketing manager<br/>Email / Slack]
```

The loop closes at the Data Layer: what the analytics module learns feeds back into the memory that the content agents read next time.

---

## 🧩 The Six Modules

### 1️⃣ Competitor Web Scraper 🔍
Pulls competitor data from social media so the content agents have real trends to work from.

- Collects posts, engagement, posting times and hashtags from competitor pages
- Does the **first cleaning pass**: unifies fields and formats into structured records
- Respects platform terms and rate limits

### 2️⃣ Multi-Agent Content System ✍️
Three agents with strict, separate jobs:

| Agent | Role | Does | Does not |
|-------|------|------|----------|
| **Agent 1** | ✍️ Copywriter | Writes the text of a post based on current trends | Pick hashtags |
| **Agent 2** | 🏷 SEO & Hashtags | Adds the right hashtags and keywords | Rewrite the copy |
| **Agent 3** | ✅ Reviewer / Quality Gate | Checks the content against the brand identity and the campaign goal, then approves or rejects it | Publish |

### 3️⃣ Auto-Publisher 📣
Gets approved content out the door, with a human in the loop.

- 🗓 **Schedule:** an automatic posting calendar connected to **Google Sheets** or **Airtable**
- 🙋 **Approval:** alerts on **Slack / Telegram** so a person approves before anything goes live (Human-in-the-loop)
- ❌ **Rejection:** rejected content is marked `rejected` in the sheet, with a `rejection_reason`, and stops there
- 🔗 **Lead link:** adds the `lead_link` to the end of the post text
- 🔌 **Publishing:** normal (organic) posts through platform APIs: **LinkedIn** and **Facebook**
- 🆔 **After publishing:** saves the platform's `post_id` next to the `content_id`

### 4️⃣ Data Layer 🧠
The memory of the whole platform.

- 🗄 **PostgreSQL / Qdrant** store campaign history: **brand voice** and **past campaign performance**
- 🧹 **Python cleaning and transformation pipelines** do the **second cleaning pass**: remove duplicates and prepare the data before anything else uses it

### 5️⃣ Leads Chatbot 💬
Manages the leads that arrive from posts.

- Receives messages on **WhatsApp / Telegram** (for example through Green API)
- Reads the `content_id` from the first message to know which post brought the lead
- **Classifies** every lead as `Qualified` or `Unqualified`
- Saves lead data to a **CRM or Google Sheets**
- **Hands important leads to the sales team** right away

### 6️⃣ Campaign Analytics 📊
Closes the loop.

- Collects results: **Engagement Rate**, **Clicks**, **Conversions**
- 📈 An **interactive dashboard** shows campaign performance and the most successful posts
- 📨 A **script analyses performance** and sends a **daily or weekly report** to the marketing manager by **email or Slack**, with suggestions for the next posts

---

## 🔗 Lead Tracking

A post does not create a lead by itself. The person taps the link in the post and sends the pre-filled message to the chatbot.

1. Each piece of content gets a `content_id` **before** publishing.
2. The publisher adds a link containing that ID to the end of the post.
3. The person taps it, WhatsApp opens with the message ready, and they send it.
4. The chatbot reads the ID, asks its questions and classifies the lead.

| Column | Example |
|--------|---------|
| `company_id` | `CO01` |
| `campaign_id` | `CM01` |
| `content_id` | `C123` |
| `post_text` | The post and its hashtags |
| `status` | `pending` / `approved` / `rejected` / `published` |
| `rejection_reason` | Empty unless rejected |
| `wa_number` | `2010XXXXXXXX` (the number connected to the chatbot) |
| `lead_link` | `https://wa.me/2010XXXXXXXX?text=...C123` |
| `post_id` | Filled after publishing |

For Telegram, the link is `https://t.me/<bot>?start=C123`.

---

## 🛠 Tech Stack

| Layer | Tools |
|-------|-------|
| Automation / orchestration | n8n |
| AI agents | LLM agents (copywriter, SEO, reviewer) |
| Scraping | Python |
| Storage | PostgreSQL, Qdrant |
| Scheduling | Google Sheets, Airtable |
| Approvals and alerts | Slack, Telegram |
| Publishing | LinkedIn API, Facebook API |
| Lead intake | WhatsApp (Green API), Telegram |
| Analytics | Dashboard + Python reporting script |

> Final choices (for example Google Sheets vs Airtable, or which dashboard tool) are decided by each module owner and listed in that module's folder.

---

## 📁 Repository Structure

```text
.
├── 01-scraper/              # Competitor data collection
├── 02-content-agents/       # Copywriter, SEO & Hashtags, Reviewer
├── 03-auto-publisher/       # Schedule, approval, publishing workflows
├── 04-data-layer/           # DB schema, cleaning pipelines, vector memory
├── 05-leads-chatbot/        # Lead intake, classification, handoff
├── 06-analytics/            # Dashboard and report script
├── docs/                    # Diagrams, handoff schemas, shared notes
├── docker-compose.yml       # Shared services
├── .env.example             # Variable names only, never real values
└── README.md
```

---

## 🚦 Getting Started

```bash
# 1. Clone
git clone <repo-url>
cd ai-marketing-platform

# 2. Copy the environment template and fill in your own values
cp .env.example .env

# 3. Start the shared services (database and vector store)
docker compose up -d

# 4. Follow the README inside the module you are working on
cd 01-scraper
```

### 🔐 Secrets policy

- Never commit tokens or keys (Meta, Telegram, LLM provider, Green API, database passwords).
- Never paste them in chats, spreadsheets or JSON workflow files.
- The owner of an account creates the credential in n8n. Everyone else uses it with **"Can use"** permission and never sees the secret.

---

## 🤝 How the Modules Connect

| From | To | Handoff |
|------|----|---------|
| Company booking | Data Layer | Company, campaign goal, brand voice |
| Scraper | Data Layer | Normalized competitor records |
| Data Layer | Content Agents | Trends, brand voice, past performance |
| Content Agents | Auto-Publisher | Post text, hashtags, `content_id`, status |
| Auto-Publisher | Leads Chatbot | Posts with a lead link |
| Leads Chatbot | CRM / Sales | Qualified leads |
| Publisher + Chatbot | Analytics | `post_id`, engagement, clicks, conversions, lead counts |
| Analytics | Data Layer and manager | Insights stored as memory, reports sent out |

Agree on the data format at each handoff early (JSON schema or table) and keep it in `docs/`.

---

## 🗺 Roadmap

- [ ] **Phase 1: Foundations.** Repo, shared database, data format for every handoff
- [ ] **Phase 2: Each module works alone.** Every owner ships a working version with test data
- [ ] **Phase 3: Wire it together.** Scraper → Data Layer → Agents → Publisher
- [ ] **Phase 4: Close the loop.** Leads chatbot and analytics feed back into memory
- [ ] **Phase 5: Polish.** Demo flow, docs, cleanup
- [ ] **Later: Paid ads.** Budget, targeting and launch through the Meta Marketing API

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
