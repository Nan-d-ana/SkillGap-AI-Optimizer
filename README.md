# PathFinder AI: Intelligent Resume Analyzer & Skill-Gap Matrix

PathFinder AI is a full-stack automated career acceleration platform built using Python (Flask) and SQLite, powered by the low-latency Google Gemini 2.5 API. The application functions as an objective Applicant Tracking System (ATS) parser that processes multi-page PDF resumes against specialized job description profiles. Beyond generating a precise match rating, the core engine cross-references missing technical qualifications to dynamically construct a personalized skill-upgrade curriculum featuring direct website course launches, YouTube crash-course lookups, and actionable project-building blueprints.

---

## 🚀 Key Features

### 🔒 Secure Authentication & Data Pipeline
* **User Management:** Secure user registry and login authorization backed by local SQLite state layers, utilizing cryptographically secure password hashing (`werkzeug.security`).
* **Dual-Phase OTP Password Recovery:** High-security password reset engine that verifies identity parameters and generates a random 6-digit verification code, securely logged to the running system terminal window.
* **Persistent Performance Logs:** Tracks historical analysis metrics, enabling students to log up to 23+ individual document evaluations and review progress trends.

### 🧠 Intelligent ATS Parsing & Auto-Retry Engine
* **PyPDF Extraction Pipeline:** Automated multi-part form file dropzone that stages PDFs locally, extracts text blocks dynamically, and safely purges the binary assets from server cache memory.
* **Intelligent 503 Bypass:** Custom API resilience wrapper with exponential backoff retries (up to 3 loops) designed to intercept and smooth out temporary Gemini cloud queue traffic bottlenecks (`503 UNAVAILABLE`).
* **Strict JSON Enforcer:** Commands structured JSON token payloads directly from `gemini-2.5-flash` to ensure immediate, syntax-safe dictionary population (`json.loads()`).

### 🗺️ AI-Driven Career Upgrade Portal
* **Direct Multi-Platform Links:** Maps missing technical keywords into clickable website search queries across Coursera, Udemy, and freeCodeCamp.
* **Instant YouTube Lookups:** Dynamic query strings that build custom practical crash-course lookup tags with a single click.
* **Dual-Action Project Blueprints:** Generates architectural blueprints for building powerful new projects from scratch, alongside explicit refactoring instructions for injecting missing skills into current projects, automatically linked to repository search criteria on GitHub.

### 💼 Verified Recruiter Portfolios
* **Case-Insensitive Vanity Links:** Auto-compiles public URLs (e.g., `/portfolio/Nandana`) utilizing case-insensitive SQL `LIKE` operator matching to ensure flawless access.
* **Milestone Timelines:** Dynamically filters and presents the user's top 3 highest-scoring performance records to visiting technical hiring managers.

---

## 🛠️ Tech Stack & Framework Architecture

* **Backend Web Framework:** Flask (Python)
* **Server-Side Templating Engine:** Jinja2 
* **Database Management System:** SQLite3 (Serverless Relational Engine)
* **Frontend UI Styling:** Tailwind CSS 
* **Core Artificial Intelligence Client:** Official Google GenAI SDK (`gemini-2.5-flash`)
* **Document Extraction:** PyPDF (`PdfReader`)

---

## 📁 System Architecture & Directory Tree

```text
ai-resume-analyzer/
│
├── app.py                     # Master application runtime backend gateway script
├── database.db                # SQLite localized binary relational tracking storage
├── requirements.txt           # Verified production Python asset index dependencies
├── .env                       # Local development environment keys configuration
├── .gitignore                 # Standard file staging repository protection system
│
├── templates/                 # Server-side layout rendering engines
│   ├── base.html              # Core application boilerplate script injector
│   ├── login.html             # Realaligned viewport-responsive sign-in layout
│   ├── register.html          # Profile initialization form interface
│   ├── forgot_password.html   # Dual-phase interactive authentication panel
│   ├── dashboard.html         # Workspace view panel featuring the interactive popup modal
│   └── portfolio.html         # Public-facing milestone portfolio tracker
│
└── uploads/                   # Temporary file-stream cache directory (Auto-purged)
