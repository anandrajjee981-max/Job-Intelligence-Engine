# 🧠 Job Intelligence Engine — Complete UI Workflow

## Project Understanding Summary

The **Job Intelligence Engine** is a fully backend-powered AI platform with **no frontend yet** (marked as 📅 Planned in the roadmap). The backend consists of a multi-stage pipeline that:

1. **Scrapes** jobs from 4 platforms (Hays, Greenhouse, LinkedIn, Indeed)
2. **Cleans & normalizes** raw data (HTML stripping, salary standardization, employment/workplace type detection)
3. **Extracts details** from job descriptions (skills, responsibilities, requirements, education, benefits)
4. **Analyzes with AI** (Gemini/OpenAI) — produces skills, ATS keywords, seniority, certifications, completeness scores
5. **Classifies** jobs into roles using taxonomy-based weighted scoring
6. **Stores** everything in MongoDB with deduplication and incremental enrichment
7. **Matches resumes** (🚧 in progress) — produces `MatchResult` with matched/missing skills and a match score
8. **Generates cold emails** via AI (Gemini/Mistral) with primary+fallback provider pattern
9. **Sends emails** via Resend API with resume PDF attachments and dry-run support

### Existing FastAPI Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/jobs` | GET | Search/filter jobs (role, source, location, job_type, salary, pagination) |
| `/jobs/{job_id}` | GET | Get single job with full details + analysis |
| `/stats` | GET | Aggregated database statistics |
| `/pipeline/run` | POST | Trigger scraping pipeline for a role (background task) |
| `/pipeline/status/{task_id}` | GET | Check pipeline run status |

### Key Data Entities

| Entity | Key Fields |
|---|---|
| **Job** (MongoDB) | title, company, location, source, url, salary, employment_type, workplace_type, skills, description, recruiter_name/email, predicted_role, match_score, analysis{} |
| **Analysis** (nested) | required_skills, preferred_skills, ats_keywords, responsibilities, seniority, experience, education, tools, certifications, culture, completeness_score |
| **MatchResult** | job_id, job_title, company_name, matched_skills, missing_skills, match_score (0-100), verdict |
| **OutreachInput** | job_id, job_title, company_name, skills, recruiter_name/email, job_description, ats_score |
| **GeneratedEmail** | job_id, provider_used, subject, body, to_email, resume_pdf_path |
| **DraftResult** | job_id, subject, body, recipient, status="draft" |
| **SendResult** | job_id, recipient, sender, status, message_id, dry_run |

---

## 🎨 Frontend Design & UI Workflow

### Design Direction

> **Dark-themed professional dashboard** with glassmorphism cards, vibrant accent gradients (blue-violet-teal), smooth micro-animations, and a sidebar navigation layout. Think: a premium analytics platform like Linear or Vercel Dashboard.

---

## Page-by-Page Breakdown

### Page 1: 🏠 Dashboard (Home)

**Purpose:** Bird's-eye view of the entire engine's state.

**Layout:**
- Top bar: Logo + "Job Intelligence Engine" + user avatar placeholder
- Left sidebar: Navigation (Dashboard, Jobs, Pipeline, Resume Match, Outreach, Analytics, Settings)
- Main content: Stat cards + quick actions + recent activity

**Data Source:** `GET /stats` + `GET /jobs?limit=5`

**UI Components:**

| Component | Content |
|---|---|
| **Stat Card: Total Jobs** | Big number from `stats.total_jobs` with a pulsing glow |
| **Stat Card: Analyzed Jobs** | From `stats.analyzed_jobs` with % indicator |
| **Stat Card: Roles Discovered** | Count of unique predicted_roles |
| **Stat Card: Pipeline Status** | Latest pipeline run status (QUEUED/RUNNING/COMPLETED) |
| **Quick Actions** | "Run Pipeline" button, "Browse Jobs" button, "Upload Resume" button |
| **Recent Jobs Feed** | Last 5 jobs added — title, company, source badge, posted date |
| **Source Distribution Chart** | Donut chart: Hays / Greenhouse / LinkedIn / Indeed |
| **Role Distribution Chart** | Horizontal bar chart of jobs per predicted_role |

---

### Page 2: 📋 Jobs Explorer

**Purpose:** Browse, search, and filter all scraped & analyzed jobs.

**Data Source:** `GET /jobs` with query params

**Layout:**
- Top: Search bar + filter chips (Role, Source, Location, Job Type, Min Salary)
- Main: Card grid / list toggle view of jobs
- Side panel: Job detail preview (slides in on click)

**Filter Bar:**
```text
[🔍 Search by title/company...]  [Role ▾]  [Source ▾]  [Location ▾]  [Type ▾]  [Salary ▾]  [Grid|List]
```

**Job Card (Grid View):**
```text
┌─────────────────────────────────────┐
│ 🏢 Google                   [Hays] │
│                                     │
│ Staff ML Engineer                   │
│ 📍 Mountain View, CA               │
│ 💼 Full-time  |  🏠 Hybrid         │
│ 💰 $150,000 – $200,000             │
│                                     │
│ Skills: Python, TensorFlow, NLP     │
│                                     │
│ Role: AIML Engineer  ⭐ 95%        │
│ Seniority: Senior                   │
└─────────────────────────────────────┘
```

**Job Card (List View):**
```text
| Title               | Company  | Location        | Role          | Score | Source | Seniority |
| Staff ML Engineer   | Google   | Mountain View   | AIML Engineer | 95%   | Hays   | Senior    |
```

**Pagination:** Offset-based (20 per page) with "Load More" or page numbers.

---

### Page 3: 🔍 Job Detail Page

**Purpose:** Full deep-dive into a single job with all extracted intelligence.

**Data Source:** `GET /jobs/{job_id}`

**Layout:** Full-width page with tabbed sections.

**Header:**
```text
← Back to Jobs

Staff ML Engineer                            [Apply →]  [Generate Email]
Google  •  Mountain View, CA  •  Full-time   
Posted: July 7, 2026  •  Source: Hays
💰 $150,000 – $200,000 / year
```

**Tabs:**

#### Tab 1: Overview
- **Job Description** — Full cleaned description text
- **Recruiter Info** — Name, email, phone, office (if available)

#### Tab 2: Intelligence Analysis
- **Summary** — AI-generated summary
- **Seniority Level** — Badge (Junior/Mid/Senior/Lead/Staff)
- **Required Skills** — Chip list
- **Preferred Skills** — Chip list (lighter color)
- **ATS Keywords** — Tag cloud or chip list
- **Responsibilities** — Bullet list
- **Tools & Technologies** — Icon chips
- **Education** — Required + Preferred
- **Experience** — "5+ years of experience"
- **Suggested Certifications** — List
- **Company Culture** — Tags
- **Completeness Score** — Circular progress (e.g., 87%)
- **Confidence** — Progress bar

#### Tab 3: Match & Outreach
- **Resume Match Score** — Large circular gauge (0-100%)
- **Verdict** — "Strong Fit" / "Partial Fit" / "Not a Fit" with color
- **Matched Skills** — Green chips ✅
- **Missing Skills** — Red chips ❌
- **Generate Email** button → opens email composer (see Outreach page)

---

### Page 4: 🚀 Pipeline Control

**Purpose:** Trigger and monitor scraping pipeline runs.

**Data Source:** `POST /pipeline/run`, `GET /pipeline/status/{task_id}`

**Layout:**

**Top Section — Trigger Pipeline:**
```text
┌──────────────────────────────────────────────┐
│  🚀 Run Scraping Pipeline                    │
│                                              │
│  Select Role:  [AIML Engineer ▾]             │
│                                              │
│  Queries that will run:                      │
│    • Machine Learning Engineer               │
│    • AI Engineer                             │
│    • Generative AI Engineer                  │
│    • LLM Engineer                            │
│    • NLP Engineer                            │
│    • Computer Vision Engineer                │
│                                              │
│  [▶ Start Pipeline]                          │
└──────────────────────────────────────────────┘
```

**Bottom Section — Pipeline History / Active Runs:**
```text
| Run ID      | Role            | Status     | Started          | Duration  |
| abc-123...  | AIML Engineer   | ✅ COMPLETED | 10 min ago      | 3m 42s    |
| def-456...  | Content Creator | 🔄 RUNNING  | 2 min ago        | —         |
| ghi-789...  | Digital Marketing| ❌ FAILED  | 1 hour ago       | 0m 12s    |
```

**Live Status Panel (when a pipeline is running):**
```text
┌──────────────────────────────────────────────┐
│  🔄 Pipeline Running: AIML Engineer          │
│                                              │
│  Step 1: Scraping .................... ✅    │
│  Step 2: Cleaning .................... ✅    │
│  Step 3: Detail Extraction ........... ✅    │
│  Step 4: Classification .............. 🔄    │
│  Step 5: JD Analysis ................. ⏳    │
│  Step 6: Storage ..................... ⏳    │
│                                              │
│  Raw: 47  |  Cleaned: 47  |  Enriched: 45   │
│  Classified: 30  |  Analyzed: 0  |  Saved: 0 │
└──────────────────────────────────────────────┘
```

---

### Page 5: 📄 Resume Intelligence (🚧 In-Progress Backend)

**Purpose:** Upload resume, match against jobs, see fit analysis.

**Layout:**

**Step 1: Upload Resume**
```text
┌──────────────────────────────────────────────┐
│                                              │
│         📄 Drag & drop your resume           │
│            or click to browse                │
│                                              │
│        Supported: PDF, DOCX                  │
│                                              │
└──────────────────────────────────────────────┘
```

**Step 2: Select Target Jobs (or match all)**
```text
[Match against all jobs]  or  [Select specific jobs ▾]
                              [Filter by role: AIML Engineer ▾]
```

**Step 3: Match Results Table**
```text
| Rank | Job Title            | Company  | Match | Verdict      | Matched Skills        | Missing Skills    |
| 1    | Staff ML Engineer    | Google   | 95%   | 🟢 Strong Fit | Python, TF, NLP       | —                |
| 2    | AI Research Scientist | Meta    | 78%   | 🟡 Partial    | Python, PyTorch       | CUDA, C++         |
| 3    | Data Analyst         | Spotify  | 32%   | 🔴 Not a Fit  | Python                | SQL, Tableau      |
```

**Clicking a row** → expands to show detailed match breakdown + "Generate Outreach Email" button.

---

### Page 6: ✉️ Outreach Center

**Purpose:** Generate, preview, edit, and send cold emails to recruiters.

**Data Source:** Outreach service (Agent1→Agent2 pipeline)

**Layout:**

**Left Panel — Email Queue / Drafts:**
```text
┌─────────────────────────────────────┐
│ 📧 Outreach Drafts           [+ New]│
│                                     │
│ ● Staff ML Engineer @ Google   ✉️   │
│   To: recruiter@google.com          │
│   Status: Draft                     │
│                                     │
│ ● AI Engineer @ Meta          ✉️   │
│   To: hr@meta.com                   │
│   Status: Sent ✅                   │
│                                     │
│ ● Data Scientist @ Amazon     ✉️   │
│   To: —                            │
│   Status: No recruiter email ⚠️     │
└─────────────────────────────────────┘
```

**Right Panel — Email Composer/Preview:**
```text
┌──────────────────────────────────────────────┐
│  To: recruiter@google.com                    │
│  Subject: Application for Staff ML Engineer  │
│  ─────────────────────────────────────────   │
│                                              │
│  Dear Hiring Manager,                        │
│                                              │
│  I am writing to express my interest in the  │
│  Staff ML Engineer position at Google...     │
│                                              │
│  [AI-generated email body here]              │
│                                              │
│  ─────────────────────────────────────────   │
│  📎 Attach Resume: resume.pdf               │
│                                              │
│  Provider: Gemini 2.5 Flash                  │
│  Generated: July 20, 2026 3:15 PM           │
│                                              │
│  [🔄 Regenerate]  [✏️ Edit]  [📤 Send]      │
│  [🧪 Dry Run]                                │
└──────────────────────────────────────────────┘
```

**Email Generation Settings (collapsible):**
- Primary AI Provider: `[Gemini ▾]`
- Fallback Provider: `[Mistral ▾]`
- Temperature: `[0.7 slider]`

---

### Page 7: 📊 Analytics Dashboard

**Purpose:** Visual analytics and insights across all collected job data.

**Data Source:** `GET /stats` + aggregations from `/jobs`

**Visualizations:**

| Chart | Type | Data |
|---|---|---|
| Jobs over time | Area chart | Jobs by `scraped_at` date |
| Role distribution | Donut chart | Jobs grouped by `predicted_role` |
| Source breakdown | Stacked bar | Jobs by `source` per role |
| Top skills | Horizontal bar | Most frequent `analysis.required_skills` |
| Seniority distribution | Pie chart | Jobs by `analysis.seniority` |
| Salary ranges | Box plot / range | `min_salary` – `max_salary` per role |
| Location heatmap | Map or treemap | Jobs by `location` / `country` |
| ATS keyword cloud | Word cloud | Most frequent `analysis.ats_keywords` |
| Completeness scores | Histogram | Distribution of `analysis.analysis_completeness_score` |
| Pipeline success rate | Gauge | Successful vs failed pipeline runs |

---

### Page 8: ⚙️ Settings

**Purpose:** Configure roles, search queries, API keys, and outreach settings.

**Sections:**

#### Role Management
- View/Add/Edit/Delete roles from `roles.json`
- Each role shows: job_titles, skills, positive_keywords, negative_keywords

#### Search Queries
- View/Edit search queries per role from `search_queries.json`

#### Outreach Configuration
- Default AI provider (Gemini / Mistral)
- Model selection per provider
- Temperature settings
- Sender email & name (Resend)

#### API Keys (masked)
- Gemini API Key: `••••••••xxxx` [Edit]
- Mistral API Key: `••••••••xxxx` [Edit]
- Resend API Key: `••••••••xxxx` [Edit]

---

## 🔄 Complete User Flow (Start to End)

```mermaid
flowchart TD
    A["🏠 User lands on Dashboard"] --> B{"What does the user want?"}
    
    B -->|"Discover new jobs"| C["🚀 Go to Pipeline Control"]
    C --> C1["Select role (e.g., AIML Engineer)"]
    C1 --> C2["Click 'Start Pipeline'"]
    C2 --> C3["Pipeline runs in background<br/>(Scrape → Clean → Extract → Analyze → Classify → Store)"]
    C3 --> C4["Pipeline completes → Dashboard stats update"]
    C4 --> D
    
    B -->|"Browse existing jobs"| D["📋 Go to Jobs Explorer"]
    D --> D1["Filter by role, source, location, salary"]
    D1 --> D2["Click on a job card"]
    D2 --> E["🔍 Job Detail Page"]
    E --> E1["View Intelligence Analysis tab"]
    E1 --> E2{"Want to apply?"}
    
    E2 -->|"Yes, match resume"| F["📄 Resume Intelligence"]
    F --> F1["Upload resume PDF/DOCX"]
    F1 --> F2["System matches resume vs job(s)"]
    F2 --> F3["View match results:<br/>Score, Matched Skills, Missing Skills, Verdict"]
    F3 --> F4{"Good match?"}
    
    F4 -->|"Yes → Outreach"| G["✉️ Outreach Center"]
    G --> G1["AI generates personalized cold email<br/>(Gemini primary, Mistral fallback)"]
    G1 --> G2["Preview email draft"]
    G2 --> G3{"Satisfied?"}
    G3 -->|"No"| G4["Edit or Regenerate"]
    G4 --> G2
    G3 -->|"Yes"| G5["Attach resume PDF"]
    G5 --> G6{"Send mode?"}
    G6 -->|"Dry Run"| G7["Test send (no actual email)"]
    G6 -->|"Live Send"| G8["Send via Resend API → Email delivered"]
    
    F4 -->|"No"| D
    E2 -->|"No"| D
    
    B -->|"View insights"| H["📊 Analytics Dashboard"]
    B -->|"Configure system"| I["⚙️ Settings"]
    
    G8 --> J["📊 Track in Application Tracker<br/>(Future Feature)"]
```

---

## 🧭 Navigation Sidebar Structure

```text
┌──────────────────────┐
│ 🧠 JIE              │
│                      │
│ 🏠 Dashboard         │
│ 📋 Jobs              │
│ 🚀 Pipeline          │
│ 📄 Resume Match      │
│ ✉️ Outreach          │
│ 📊 Analytics         │
│ ──────────────────── │
│ ⚙️ Settings          │
└──────────────────────┘
```

---

## 📱 Responsive Behavior

| Breakpoint | Layout |
|---|---|
| **Desktop (>1200px)** | Sidebar visible + main content + side panel |
| **Tablet (768-1200px)** | Collapsible sidebar (hamburger) + main content |
| **Mobile (<768px)** | Bottom tab navigation + stacked cards + full-page detail views |

---

## 🗄️ Backend ↔ Frontend Mapping

| Frontend Page | Backend API / Service | Status |
|---|---|---|
| Dashboard | `GET /stats`, `GET /jobs?limit=5` | ✅ Ready |
| Jobs Explorer | `GET /jobs` with filters | ✅ Ready (needs `search` method) |
| Job Detail | `GET /jobs/{job_id}` | ✅ Ready |
| Pipeline Control | `POST /pipeline/run`, `GET /pipeline/status/{id}` | ✅ Ready |
| Resume Match | Resume matching service (Agent 1) | 🚧 In Progress |
| Outreach | `OutreachService.process_outreach()` | ✅ Ready (needs API endpoint) |
| Analytics | `GET /stats` + new aggregation endpoints | ⚠️ Needs new endpoints |
| Settings | Config files (`roles.json`, `search_queries.json`, etc.) | ⚠️ Needs CRUD endpoints |

### New API Endpoints Needed

| Endpoint | Method | Purpose |
|---|---|---|
| `/outreach/generate` | POST | Generate email for a match result |
| `/outreach/send` | POST | Send a draft email |
| `/outreach/drafts` | GET | List all drafts |
| `/resume/upload` | POST | Upload resume file |
| `/resume/match` | POST | Match resume against job(s) |
| `/analytics/skills` | GET | Top skills aggregation |
| `/analytics/salary` | GET | Salary range by role |
| `/analytics/timeline` | GET | Jobs over time |
| `/config/roles` | GET/POST/PUT/DELETE | CRUD for roles |
| `/config/queries` | GET/POST/PUT/DELETE | CRUD for search queries |

---

## Key Design Principles

1. **Everything the backend has should be visible** — no hidden intelligence data
2. **The pipeline progress should feel live** — WebSocket or polling for status
3. **Email generation is the final outcome** — it's the money shot of the platform
4. **Resume upload is the user's input** — make it feel premium and reassuring
5. **Analytics should be data-dense but clean** — no empty states, show what matters
6. **Every job card should show AI intelligence** — seniority, top skills, completeness score visible at a glance
