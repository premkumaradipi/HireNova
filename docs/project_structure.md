# HireNova project structure

The tree below describes application files and the requested documentation. Local-only databases, virtual-environment packages, Python bytecode, and workspace runtime files are intentionally not part of a GitHub checkout.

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
├── HireNovaEnv/                         # Local virtual environment; ignored by Git
├── HireNovaConnect/                     # Django workspace and manage.py directory
│   ├── manage.py
│   ├── db.sqlite3                       # Existing local database; ignored by Git
│   ├── requirements.txt                 # Includes the root requirements file
│   ├── HireNovaConnect/                 # Django settings/URL/ASGI/WSGI package
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── delivery/                        # Django application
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
└── streamlit_app/                       # Streamlit authentication/front door
    ├── app.py
    ├── common.py
    └── pages/
        ├── 1_Landing.py
        ├── 2_SignIn.py
        └── 3_SignUp.py
```

The current workspace also contains `.github/modernize/.runtime/agent-hooks/`, which is local tooling metadata and is excluded from Git. The outer `HireNovaConnect/` directory contains the inner `HireNovaConnect/` Python package; the latter is the renamed Django project module, while `delivery/` remains the installed Django application.

## Important modules

| Path | Responsibility |
|---|---|
| `streamlit_app/app.py` | Streamlit entry point; routes to the landing page. |
| `streamlit_app/pages/` | Landing, account creation, and sign-in user interfaces. |
| `streamlit_app/common.py` | Initializes Django in Streamlit, provides account/password helpers, and creates the Django login handoff link. |
| `HireNovaConnect/manage.py` | Django management command entry point. |
| `HireNovaConnect/HireNovaConnect/settings.py` | Django settings, installed apps, SQLite configuration, static files, and project module references. |
| `HireNovaConnect/HireNovaConnect/urls.py` | Root URL configuration; delegates application routes to `delivery.urls`. |
| `HireNovaConnect/delivery/views.py` | HTTP page handlers, authentication/session handoff, job management, job search, saved jobs, and applications. |
| `HireNovaConnect/delivery/models.py` | SQLite-backed `User`, `Job`, `SavedJob`, and `AppliedJob` models. |
| `HireNovaConnect/delivery/templates/delivery/` | Django-rendered portal, admin, authentication, and job workflow pages. |
| `HireNovaConnect/delivery/static/style.css` | Shared Django website stylesheet. |
| `HireNovaConnect/delivery/migrations/` | Database schema history. |
| `HireNovaConnect/delivery/tests.py` | Django model, view, login-handoff, and job workflow tests. |
| `requirements.txt` | Shared Django and Streamlit dependency pins. |

## Data and execution boundaries

- Both applications use the same local SQLite database at `HireNovaConnect/db.sqlite3`; the file is preserved locally and excluded from Git.
- Streamlit imports Django and the `delivery` models directly through `common.py`; this is not a REST API integration.
- Browser navigation between the two sites uses Django's one-time, short-lived login handoff URL.
- Run Django from the outer `HireNovaConnect/` directory. Run Streamlit from the repository root.
- The `HireNovaEnv/` directory is already present in this workspace and must not be committed.
