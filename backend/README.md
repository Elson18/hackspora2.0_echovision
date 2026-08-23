# AI-Powered Citizen Complaint Portal Backend

A production-ready FastAPI backend for an AI-Powered Citizen Complaint Portal. It enables citizens to file complaints interactively via a conversational state-machine chatbot, auto-assesses issues using OpenAI-compatible APIs (with rule-based fallbacks), geo-tags locations, filters duplicate submissions geospatially, maps local issues, tracks status histories, and offers rich analytics metrics for administrative dashboards.

---

## 1. Technology Stack
- **FastAPI**: Asynchronous API framework.
- **MongoDB**: Geocoded Document Store.
- **Motor / PyMongo**: Asynchronous driver access.
- **Pydantic v2**: Strict schema type validation.
- **JWT (Jose)**: Stateless authentication tokens.
- **Passlib & Bcrypt**: Secure credential hashing.
- **Geopy**: Reverse geocoding matching local coordinate locations.
- **Pytest**: Integration and unit testing.
- **Docker & Docker-Compose**: Standard container orchestration.

---

## 2. Project Architecture

This codebase enforces clean separation of concerns:
**API Routes (Controllers) → Services (Business Logic) → Repositories (Database Actions) → Database Models**

```text
backend/
├── app/
│   ├── main.py                 # FastAPI Application Setup
│   ├── core/
│   │   ├── config.py           # Settings and env variables
│   │   ├── security.py         # JWT and password utilities
│   │   ├── database.py         # Motor setup and index creation
│   │   └── exceptions.py       # Global custom error formatters
│   ├── models/
│   │   ├── user.py             # User DB mapping & roles
│   │   ├── complaint.py        # Complaint, location details & history
│   │   ├── department.py       # Department details
│   │   ├── officer.py          # Officer mapping
│   │   ├── feedback.py         # Citizen feedback
│   │   └── notification.py     # In-app notifications
│   ├── schemas/                # Request/response validation schemas
│   ├── api/                    # Endpoint routers
│   ├── services/               # Core business services
│   ├── repositories/           # Database collection operations
│   └── utils/                  # ID generator & file validators
└── tests/                      # Automated pytest suite
```

---

## 3. Role-Based Permissions

- **CITIZEN**: Register/login, interact with chatbot, submit complaints & upload evidence, view own complaints, track progress, add comments, submit feedback or reopen resolved complaints.
- **OFFICER**: View assigned complaints, update progress state (`IN_PROGRESS`), submit resolution notes/evidence.
- **ADMIN**: View all complaints, assign issues to departments/officers, manage categories, change priority, override details, view maps & duplicate reports.
- **SUPER_ADMIN**: Manage admins, configuration settings, full analytics, and categories.

---

## 4. Chatbot State Machine

The chatbot progressively collects complaint parameters to verify details:

```text
START ──> intent check ──> COLLECT_DESCRIPTION ──> COLLECT_LOCATION ──> REQUEST_EVIDENCE ──> PREVIEW ──> USER_CONFIRMATION ──> SUBMIT
```
Additionally tracks active complaints instantly if the citizen supplies a `CIV-YYYY-NNNNNN` identifier.

---

## 5. Setup & Running Locally

### Prerequisites
- Python 3.11+
- MongoDB instance running locally on `mongodb://localhost:27017`

### Step 1: Clone and install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Configure Environment
Copy `.env.example` to `.env` and fill in properties:
```bash
copy .env.example .env
```

### Step 3: Seed Database
Populate standard departments and default users (`admin@example.com`, `officer@example.com`, `citizen@example.com` - all default password: `password123`):
```bash
python -m app.seed
```

### Step 4: Run Application
```bash
uvicorn app.main:app --reload
```
Navigate to `http://localhost:8000/docs` to view interactive OpenAPI documentation.

---

## 6. Docker Container Orchestration

Run database and backend container instances synchronously:
```bash
docker compose up --build
```
This maps MongoDB database volume storage locally and mounts application uploads.

---

## 7. Testing

Run the full automated integration test suite containing auth validations, workflow transitions, AI fallbacks, and duplicate geospatial checks:
```bash
pytest
```
