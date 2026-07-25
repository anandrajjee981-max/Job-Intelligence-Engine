# 🚀 Job Intelligence Engine

<p align="center">

# AI-Powered Recruitment Intelligence Platform

### Discover • Analyze • Match • Optimize • Apply

An end-to-end AI platform that automates job discovery, job intelligence extraction, resume optimization, recruiter intelligence, and recruitment workflow automation.

</p>

---

## 📖 Overview

Job Intelligence Engine is a modular AI-powered recruitment platform that automates the complete hiring workflow—from discovering jobs across multiple platforms to intelligently analyzing job descriptions, extracting structured insights, optimizing resumes for ATS systems, and preparing recruiter outreach.

Instead of manually searching job portals, reading lengthy job descriptions, identifying recruiters, and tailoring resumes for every application, the platform builds structured job intelligence using AI, data engineering, and scalable service-oriented architecture.

The project combines web scraping, artificial intelligence, natural language processing, resume intelligence, recruiter intelligence, and analytics into a unified recruitment automation platform.

---

# ✨ Features

## 🌐 Multi-Platform Job Discovery

Supported Job Sources

- ✅ Hays
- ✅ LinkedIn
- ✅ Greenhouse
- ✅ Indeed

### Highlights

- API-driven scraping
- High-speed crawling
- Cursor-based pagination
- Incremental updates
- Duplicate detection
- Unified job model generation
- Recruiter extraction
- Raw API archival

---

## 🧹 Intelligent Data Processing

Automatically performs

- HTML Cleaning
- Text Normalization
- Salary Standardization
- Employment Type Detection
- Workplace Type Detection
- Date Parsing
- Location Normalization
- Structured Data Transformation

---

## 🧠 AI Job Intelligence Engine

Automatically extracts

- Required Skills
- Preferred Skills
- Responsibilities
- Qualifications
- Education Requirements
- Experience Requirements
- ATS Keywords
- Technologies
- Benefits
- Seniority Level
- Completeness Score

using Large Language Models with offline fallback support.

---

## 📄 Resume Intelligence Engine

Integrated AI-powered Resume Intelligence capable of

- Resume Parsing
- Resume–Job Description Matching
- ATS Analysis
- Resume Optimization
- AI Resume Rewriting
- Resume Rendering
- PDF Generation
- DOCX Generation
- HTML Resume Generation

---

## 👤 Recruiter Intelligence

Automatically extracts

- Recruiter Name
- Recruiter Email
- Hiring Contact Information

without opening individual job pages whenever available.

---

## 📦 Storage Layer

- MongoDB Repository
- Repository Pattern
- Incremental Updates
- Duplicate Detection
- CRUD Operations
- Unified Job Repository

---

## 🔍 Classification Engine

- Taxonomy-Based Classification
- Weighted Scoring
- Keyword Matching
- Similarity Matching
- Positive / Negative Classification

---

## ⚡ FastAPI Backend

REST APIs for

- Job Search
- Job Retrieval
- Statistics
- Pipeline Execution
- Resume Optimization

---

# 🏗 System Architecture

```text
                          Job Sources
 ┌──────────────────────────────────────────────────────────┐
 │ Hays │ LinkedIn │ Greenhouse │ Indeed │ Future Sources │
 └──────────────────────────────────────────────────────────┘
                          │
                          ▼
                 Unified Scraper Engine
                          │
                          ▼
            Cleaning & Normalization Layer
                          │
                          ▼
             AI Job Intelligence Analyzer
                          │
             ┌────────────┴────────────┐
             ▼                         ▼
   Recruiter Intelligence      Classification Engine
             │                         │
             └────────────┬────────────┘
                          ▼
                 MongoDB Job Repository
                          │
                          ▼
              Resume Intelligence Engine
                          │
                          ▼
                Resume–JD Matching Engine
                          │
                          ▼
                   ATS Optimization
                          │
                          ▼
                 AI Resume Rewriting
                          │
                          ▼
                  Resume Generation
                          │
                          ▼
               Recruiter Outreach Engine
                          │
                          ▼
                 Application Tracker
```

---

# ⚙️ Technology Stack

## Backend

- Python
- FastAPI

## AI / Machine Learning

- Google Gemini
- OpenAI
- Sentence Transformers
- FAISS
- Scikit-learn

## Web Scraping

- Playwright
- Requests
- BeautifulSoup

## Database

- MongoDB

## Data Processing

- Pandas
- JSON

## Development Tools

- Git
- GitHub
- GitHub Projects
- GitHub Issues

---

# 📂 Project Structure

```text
analysis/
config/
data/
filtering/
llm/
models/
pipeline/
preprocessing/
resume/
schemas/
scraper/
search/
services/
storage/
taxonomy/
tests/
utils/
```

---

# 🔄 End-to-End Pipeline

```text
Job Search
      │
      ▼
Multi-Platform Scrapers
      │
      ▼
Raw Job Data
      │
      ▼
Cleaning & Normalization
      │
      ▼
AI Job Intelligence
      │
      ▼
Recruiter Intelligence
      │
      ▼
Classification Engine
      │
      ▼
MongoDB Repository
      │
      ▼
Resume Intelligence
      │
      ▼
Resume–JD Matching
      │
      ▼
ATS Analysis
      │
      ▼
Resume Optimization
      │
      ▼
AI Resume Rewrite
      │
      ▼
Resume Generation
      │
      ▼
Recruiter Outreach
      │
      ▼
Application Tracking
```

---

# 📊 Current Progress

| Module | Status |
|---------|--------|
| Multi-platform Scrapers | ✅ Completed |
| Data Cleaning Pipeline | ✅ Completed |
| Job Intelligence Engine | ✅ Completed |
| Recruiter Intelligence | ✅ Completed |
| MongoDB Repository | ✅ Completed |
| Classification Engine | ✅ Completed |
| FastAPI Backend | ✅ Completed |
| Resume Intelligence Integration | ✅ Completed |
| Resume Parsing | ✅ Completed |
| Resume–JD Matching | ✅ Completed |
| ATS Analysis | ✅ Completed |
| AI Resume Rewriting | ✅ Completed* |
| Resume Rendering | ✅ Completed |
| Recruiter Outreach | 🚧 In Progress |
| Email Automation | 🚧 In Progress |
| Application Tracker | 🚧 In Progress |
| Frontend Dashboard | 📅 Planned |

> **Note:** AI Resume Rewriting requires access to a valid LLM API (e.g., Gemini/OpenAI). The integration pipeline is complete.

---

# 🚀 Roadmap

## ✅ Completed

- Multi-platform Scraper Framework
- Hays API Integration
- Greenhouse Integration
- LinkedIn Integration
- Indeed Integration
- Cleaning Pipeline
- Job Intelligence Engine
- Recruiter Intelligence
- MongoDB Storage
- Classification Engine
- FastAPI Backend
- Resume Intelligence Integration
- ATS Resume Analysis
- AI Resume Rewriter

---

## 🚧 In Progress

- Recruiter Outreach Automation
- AI Email Generation
- Application Tracker

---

## 🔜 Planned

- Frontend Dashboard
- Resume Generator
- AI Career Assistant
- Analytics Dashboard
- Docker Deployment
- Kubernetes Deployment
- Cloud Hosting

---

# 👥 Team

## Project Lead

### **Surya Kumar Srivastava**

Responsible for

- Solution Architecture
- AI System Design
- Multi-platform Scraper Development
- Resume Intelligence Integration
- Technical Leadership
- Git Workflow
- Team Coordination
- Code Reviews

---

## Contributors

| Member | Responsibility |
|---------|----------------|
| **Surya Kumar Srivastava** | Multi-platform Scrapers, AI Integration, Architecture |
| **Gauri Khatokar** | Data Cleaning & Preprocessing |
| **Pratham Singh Shaurya** | Classification Engine & Backend APIs |
| **Manasvi Vaity** | Job Intelligence |
| **Ashmit Pradhan** | Resume Intelligence |
| **Soham** | ATS Optimization |
| **Anand Raj** | Recruiter Outreach |
| **Pragyan** | Email Automation |

---

# 🚀 Getting Started

```bash
# Clone repository
git clone https://github.com/<your-username>/job-intelligence-engine.git

# Navigate to project
cd job-intelligence-engine

# Install dependencies
pip install -r requirements.txt

# Run FastAPI
uvicorn app:app --reload
```

---

# 🤝 Contributing

We welcome contributions.

1. Fork the repository
2. Create a feature branch

```bash
git checkout -b feature/your-feature
```

3. Commit your changes

```bash
git commit -m "Add new feature"
```

4. Push your branch

```bash
git push origin feature/your-feature
```

5. Open a Pull Request

---

# 📜 License

This project is currently under active development.

---

# 🌟 Project Highlights

- AI-Powered Recruitment Platform
- Modular Service-Oriented Architecture
- Multi-Platform Job Scraping
- AI Job Intelligence
- Resume Intelligence Engine
- ATS Resume Optimization
- Recruiter Intelligence
- FastAPI Backend
- MongoDB Storage
- Production-Ready Scalable Design

---

<p align="center">

## ⭐ Building the Future of AI-Powered Recruitment ⭐

Made with ❤️ by **Team Job Intelligence Engine**

If you found this project useful, consider giving it a ⭐ on GitHub!

</p>
