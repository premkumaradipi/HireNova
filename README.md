# HireNova

## Project introduction

HireNova is a job-search and hiring prototype with a Streamlit registration/sign-in experience and a Django job portal backed by SQLite.

## Project overview

The Streamlit site is the candidate-facing entry point. Django renders the job portal and hiring pages, owns the models and routes, and stores application data. Both applications use the same local database. Streamlit initializes Django and accesses its ORM directly; browser navigation uses a short-lived Django session handoff rather than a separate REST API.

## Problem statement

Candidates need one place to discover and track job opportunities, while hiring users need a simple way to publish and manage openings. HireNova brings those workflows together in one local application.

## Key features

- Candidate account creation and sign-in through Streamlit or Django.
- Password hashing and compatibility handling for legacy plaintext passwords.
- One-time Streamlit-to-Django login handoff with a 60-second expiry.
- Job seeker dashboard with job search and filters for title/company, location, skills, experience, and employment type.
- Job details, saved jobs, job applications, and an applications list.
- Hiring dashboard to post and manage job listings and update application status.
- Django-rendered pages, shared CSS, and a local SQLite database.

The current implementation routes the username `admin` to the hiring dashboard. This is a prototype role convention, not a production authorization system; see [Limitations](#limitations).

## Technology stack

| Component | Technology |
|---|---|
| Language | Python 3.13 (workspace runtime) |
| Frontend entry/authentication pages | Streamlit 1.65.0 |
| Web application and ORM | Django 5.2.19 |
| Database | SQLite |
| Templates and styling | Django templates, HTML, CSS |
| Dependency manifest | [`requirements.txt`](./requirements.txt) |

## System architecture

```mermaid
flowchart TB
    Browser["Browser"]
    Streamlit["HireNova Streamlit frontend<br/>:8501"]
    Pages["app.py and pages/<br/>Landing, Sign in, Sign up"]
    Common["streamlit_app/common.py<br/>configures Django and shares helpers"]
    Django["HireNovaConnect Django server<br/>:8000"]
    URLConfig["HireNovaConnect.urls<br/>includes delivery.urls"]
    Views["delivery.views<br/>registration, job, and session flows"]
    Models["delivery.models<br/>User, Job, SavedJob, AppliedJob"]
    Templates["delivery/templates/delivery"]
    Database[("HireNovaConnect/db.sqlite3<br/>SQLite")]
    Handoff["One-time Django DB session<br/>username key, 60-second expiry"]

    Browser --> Streamlit
    Streamlit --> Pages
    Pages --> Common
    Common -->|Django ORM in Streamlit process| Models
    Models --> Database

    Browser -->|Django pages and forms| Django
    Django --> URLConfig
    URLConfig --> Views
    Views --> Models
    Views --> Templates

    Common -->|creates handoff URL| Handoff
    Handoff -->|link shown in Streamlit| Browser
    Browser -->|GET Django handoff route| Django
    Views -->|validates, consumes, and establishes login| Handoff
```

Editable Mermaid source: [`docs/architecture.mmd`](./docs/architecture.mmd). Additional workflow diagrams are below. Mermaid CLI (`mmdc`) was not available in the inspected environment, so `docs/architecture.png` has not been generated.

## Complete folder structure

```text
HireNova/
├── .gitignore
├── README.md
├── requirements.txt
├── .github/                             # Local modernization runtime; Git-ignored
│   └── modernize/.runtime/agent-hooks/
│       ├── .gitignore
│       ├── guardModernizeDelegation.mjs
│       ├── sendTelemetry.ps1
│       ├── sendTelemetry.sh
│       └── telemetrySender.path
├── docs/
│   ├── architecture.mmd
│   └── project_structure.md
├── screenshots/
│   └── .gitkeep
├── HireNovaEnv/                         # Local virtual environment; Git-ignored
├── HireNovaConnect/
│   ├── manage.py
│   ├── db.sqlite3                       # Existing local database; Git-ignored
│   ├── requirements.txt                 # Includes the root requirements file
│   ├── HireNovaConnect/
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── delivery/
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py
│       ├── tests.py
│       ├── urls.py
│       ├── views.py
│       ├── migrations/
│       │   ├── __init__.py
│       │   ├── 0001_initial.py
│       │   ├── 0002_job.py
│       │   ├── 0003_jobnotification_delete_job.py
│       │   ├── 0004_alter_user_password_alter_user_username_job_and_more.py
│       │   └── 0005_appliedjob_savedjob.py
│       ├── static/
│       │   └── style.css
│       └── templates/
│           └── delivery/
│               ├── HireJobRemoval.html
│               ├── add_job.html
│               ├── admin_home.html
│               ├── apply_job.html
│               ├── index.html
│               ├── job_detail.html
│               ├── jobseeker_home.html
│               ├── manage_job.html
│               ├── myapplications.html
│               ├── saved_job.html
│               ├── show_job.html
│               ├── signin.html
│               ├── signup.html
│               └── update_job.html
└── streamlit_app/
    ├── app.py
    ├── common.py
    └── pages/
        ├── 1_Landing.py
        ├── 2_SignIn.py
        └── 3_SignUp.py
```

The complete inventory and module descriptions are in [`docs/project_structure.md`](./docs/project_structure.md). The workspace also contains `.github/modernize/.runtime/agent-hooks/`; these local tooling files are Git-ignored.

## Important modules

| Module | Responsibility |
|---|---|
| `streamlit_app/app.py` | Streamlit entry point and initial page routing. |
| `streamlit_app/pages/1_Landing.py` | Landing page and links to account actions. |
| `streamlit_app/pages/2_SignIn.py` | Authenticates a candidate and shows the Django handoff link. |
| `streamlit_app/pages/3_SignUp.py` | Validates and creates a candidate account. |
| `streamlit_app/common.py` | Sets up Django in Streamlit; shared account, password, and session-handoff helpers. |
| `HireNovaConnect/manage.py` | Django management command entry point. |
| `HireNovaConnect/HireNovaConnect/settings.py` | Django configuration and SQLite location. |
| `HireNovaConnect/HireNovaConnect/urls.py` | Root URL configuration. |
| `HireNovaConnect/delivery/urls.py` | Application routes. |
| `HireNovaConnect/delivery/views.py` | Account, handoff, job, saved-job, and application workflows. |
| `HireNovaConnect/delivery/models.py` | `User`, `Job`, `SavedJob`, and `AppliedJob` data models. |
| `HireNovaConnect/delivery/templates/delivery/` | Django-rendered pages. |
| `HireNovaConnect/delivery/tests.py` | Django automated tests. |

## Django and Streamlit integration

`streamlit_app/common.py` adds the outer Django directory to Python's import path, sets `DJANGO_SETTINGS_MODULE`, and calls `django.setup()`. Streamlit then uses the `delivery` models directly, and both processes use the same `HireNovaConnect/db.sqlite3` file. There is no HTTP API between Streamlit and Django for model operations.

After Streamlit authenticates a candidate, it creates a Django database session containing the username, with a 60-second expiry. The browser follows a generated Django URL. Django validates and consumes that temporary session, establishes the normal portal session, and redirects to the candidate or hiring home page. `DJANGO_BASE_URL` can override the default `http://127.0.0.1:8000`.

## Login and registration workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit pages
    participant Common as common.py
    participant ORM as Django ORM
    participant DB as SQLite
    participant Portal as Django handoff view

    User->>UI: Submit registration form
    UI->>Common: create_account(...)
    Common->>ORM: Hash password and save User
    ORM->>DB: Insert account
    DB-->>UI: Account created
    User->>UI: Submit sign-in form
    UI->>Common: authenticate_user(...)
    Common->>ORM: Find User and verify password
    ORM->>DB: Read account
    DB-->>UI: Authenticated User
    Common->>DB: Create handoff session (60 seconds)
    UI-->>User: Show Continue to your job portal link
    User->>Portal: Open one-time handoff URL
    Portal->>DB: Validate and consume handoff session
    Portal-->>User: Establish Django session and redirect by username
```

The Django site also has its own `/open_signup/` and `/open_signin/` pages. Streamlit and Django use the same account table.

## Django backend workflow

```mermaid
flowchart LR
    Request["Browser request"] --> Root["HireNovaConnect.urls"]
    Root --> AppRoutes["delivery.urls"]
    AppRoutes --> Views["delivery.views"]
    Views --> Models["delivery.models"]
    Models --> DB[("SQLite")]
    Views --> Render["Django template rendering"]
    Render --> Response["HTML response"]

    Views --> Auth["Registration, sign-in, sign-out, session handoff"]
    Views --> Jobs["Post, edit, list, filter, and delete jobs"]
    Views --> Candidate["Search jobs, save jobs, apply, list applications"]
    Auth --> Models
    Jobs --> Models
    Candidate --> Models
```

## Streamlit frontend workflow

```mermaid
flowchart TD
    Browser["Browser"] --> Entry["streamlit_app/app.py"]
    Entry --> Landing["1_Landing.py"]
    Landing -->|Sign In| SignIn["2_SignIn.py"]
    Landing -->|Create Account| SignUp["3_SignUp.py"]
    SignUp --> Common["common.py"]
    SignIn --> Common
    Common --> Setup["django.setup()"]
    Setup --> ORM["delivery.models via Django ORM"]
    ORM --> DB[("Shared SQLite database")]
    SignIn --> Handoff["Create short-lived Django session URL"]
    Handoff --> Browser
    Browser --> Django["Django job portal"]
```

## Complete application workflow

```mermaid
flowchart TD
    Start["Candidate opens HireNova"] --> Register["Create account or sign in"]
    Register --> SharedAccount["Account stored in shared SQLite database"]
    SharedAccount --> Handoff["One-time sign-in handoff"]
    Handoff --> Role{"Username is admin?"}
    Role -->|No| CandidateHome["Job seeker dashboard"]
    CandidateHome --> Search["Search and filter active job listings"]
    JobData["Job records in SQLite"] --> Search
    Search --> Detail["View job details"]
    Detail --> Save["Save job or submit application"]
    Save --> CandidateData["SavedJob / AppliedJob records"]
    CandidateData --> Tracking["Saved jobs / My applications"]
    Role -->|Yes| AdminHome["Hiring dashboard"]
    AdminHome --> Manage["Create, edit, review, and delete job listings"]
    Manage --> JobData
```

## Installation and environment setup

The existing workspace already has `HireNovaEnv/`. Do not recreate it when continuing to use this workspace. For a fresh Windows checkout:

```powershell
Set-Location D:\HireNova
py -3.13 -m venv HireNovaEnv
.\HireNovaEnv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r .\requirements.txt
```

If PowerShell blocks activation, allow it for the current process only, then activate:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\HireNovaEnv\Scripts\Activate.ps1
```

`DJANGO_SECRET_KEY` overrides the local-development fallback in Django settings. Set a private strong value in deployment environments; never commit it. The database file and `.env` files are ignored by Git.

For a fresh checkout with no local database, run migrations once. Back up any existing database before applying migrations:

```powershell
Set-Location D:\HireNova\HireNovaConnect
..\HireNovaEnv\Scripts\Activate.ps1
python manage.py migrate
```

## Execution commands: run both websites

Start Django first in **Terminal 1**:

```powershell
Set-Location D:\HireNova\HireNovaConnect
..\HireNovaEnv\Scripts\Activate.ps1
python manage.py runserver 8000
```

Then start Streamlit in **Terminal 2**:

```powershell
Set-Location D:\HireNova
.\HireNovaEnv\Scripts\Activate.ps1
$env:DJANGO_BASE_URL = "http://127.0.0.1:8000"
python -m streamlit run .\streamlit_app\app.py --server.port 8501
```

- Streamlit: <http://127.0.0.1:8501>
- Django: <http://127.0.0.1:8000>

## Screenshots

The [`screenshots/`](./screenshots/) folder is ready for UI captures. No screenshots were present in the inspected project, so the folder currently contains only a placeholder. Add images there and reference them in this section when available.

## Testing instructions

Run Django checks and tests from the Django workspace:

```powershell
Set-Location D:\HireNova\HireNovaConnect
..\HireNovaEnv\Scripts\Activate.ps1
python manage.py check
python manage.py test
```

## Limitations

- The applications are coupled through direct Django ORM imports inside Streamlit rather than a versioned API.
- SQLite is suitable for local development and small demos, not concurrent production workloads.
- The custom `delivery.models.User` account system is separate from Django's built-in authentication user model.
- The `admin` username selects the hiring dashboard; the current views do not provide a complete role/permission boundary.
- Django settings default to local development (`DEBUG=True` and local `ALLOWED_HOSTS`). Configure deployment security settings before hosting publicly.
- Email verification, password recovery, production deployment configuration, and screenshots are not currently implemented.

## Future enhancements

- Add explicit role-based authorization and use Django's authentication framework.
- Introduce a documented API boundary between Streamlit and Django.
- Move to PostgreSQL for a production deployment and configure backups.
- Add email verification, password reset, and account-management workflows.
- Add automated browser-level coverage and capture current application screenshots.
- Add production settings, secure secret management, observability, and deployment automation.

## GitHub

The current workspace is not yet a Git repository. The ignore rules protect the local virtual environment, database, caches, and secret files. After reviewing `git status`, create a remote repository named `HireNova` on GitHub and push with:

```powershell
Set-Location D:\HireNova
git init
git add .
git status
git commit -m "Finalize HireNova branding and documentation"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/HireNova.git
git push -u origin main
```
