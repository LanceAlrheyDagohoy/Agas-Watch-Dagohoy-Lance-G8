# Agas-Watch
### A Crowdsourced Water Supply and Schedule Monitor

Agas-Watch is a web-based application designed to help residents of Talisay City, Cebu, monitor and report their local water supply conditions. It allows residents to submit water status reports and view community-submitted reports based on their Barangay and Zone.

The system aims to help households stay informed about water availability and plan their daily activities despite unpredictable water supply schedules.

## Live Deployment

**Live Application:** https://agas-watch-dagohoy-lance-g8.onrender.com/

**GitHub Repository:** https://github.com/LanceAlrheyDagohoy/Agas-Watch-Dagohoy-Lance-G8

## Project Information

| Details | Description |
|---|---|
| Project Name | Agas-Watch |
| Project Type | Web-Based Application |
| Backend | Python Django |
| Frontend | Django Templates, HTML, CSS |
| Database | Supabase PostgreSQL |
| Hosting Provider | Render |
| Coverage Area | Talisay City, Cebu, Philippines |
| Development Status | Deployed |

## Core Features

### 1. Account Management
- User registration and login.
- User authentication and logout.
- Role-based access for Residents, Zone Managers, and Administrators.
- User profile viewing and editing.
- Zone assignment for Zone Managers and Residents.

### 2. Agas Reporter
- Submit water supply reports.
- Select from three water conditions: Strong, Weak, and No Water.
- Automatically associate reports with the resident's selected Zone.
- Add optional remarks to reports.
- Automatically record the report submission date and time.

### 3. Report History
- View previously submitted reports.
- Display reports within the preceding 24 hours.
- Edit and delete reports submitted by the logged-in resident.
- Restrict report modifications to their respective owners.

### 4. Zone Tracker
- Display the latest qualifying community-reported water status for a Zone.
- Show Strong, Weak, No Water, or Unknown / No Recent Reports.
- Use the latest report submitted within the preceding 24 hours.
- Display the report timestamp.

### 5. Community Reports
- View water reports submitted by other residents.
- Filter reports by Barangay and Zone.
- Browse reports through pagination.
- View report details, including status, remarks, reporter, and timestamp.

### 6. Community Alerts
- Detect repeated No Water reports within the same Zone.
- Display an alert when at least three No Water reports are submitted within a one-hour period.
- Calculate alerts using community-submitted reports.

### 7. Water Status Map
- Display active Zones on an interactive map.
- Show the latest qualifying water status for each Zone.
- Use status markers to help users understand reported water conditions.
- Display the report timestamp.

**Note:** The current sample Zone coordinates are approximate demonstration coordinates based on Barangay locations. They are not verified, surveyed locations.

### 8. Community Contribution Statistics
- Display city-wide community reporting statistics.
- Show report counts and active Zone information.

### 9. Role-Based Dashboards
- Resident dashboard for reporting and monitoring water conditions.
- Zone Manager dashboard for monitoring an assigned Zone.
- Administrator dashboard for system administration.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| Django Templates | Frontend rendering |
| HTML5 | Page structure |
| CSS3 | User interface styling |
| Supabase PostgreSQL | Database management |
| WhiteNoise | Static file serving |
| Gunicorn | Production application server |
| Render | Web application hosting |
| Git and GitHub | Version control and collaboration |

## Database Models

- **User** - Stores user account information, roles, and selected Zone.
- **Barangay** - Stores Barangay information within Talisay City.
- **Zone** - Stores Zones associated with each Barangay.
- **WaterReport** - Stores resident-submitted water supply reports.

The current geographical dataset contains 22 Barangays and 66 sample Zones. The sample Zone names should not be treated as verified official subdivisions.

## Test Accounts

The following accounts are intended for testing the deployed application. Replace the placeholders with dedicated test account credentials before committing this README.

| Role | Test Username | Test Password |
|---|---|---|
| Administrator | `[ADMIN_TEST_USERNAME]` | `[ADMIN_TEST_PASSWORD]` |
| Zone Manager | `[ZONE_MANAGER_TEST_USERNAME]` | `[ZONE_MANAGER_TEST_PASSWORD]` |
| Resident | `[RESIDENT_TEST_USERNAME]` | `[RESIDENT_TEST_PASSWORD]` |

**Important:** These must be dedicated testing accounts only. Do not use personal accounts, real user credentials, or passwords reused on other services. Since this repository is public, anyone can view these test credentials.

## Project Setup

### Prerequisites

Make sure the following are installed:

- Python
- Git
- Visual Studio Code or another code editor
- Access to an authorized Supabase PostgreSQL database

### 1. Clone the Repository

```bash
git clone https://github.com/LanceAlrheyDagohoy/Agas-Watch-Dagohoy-Lance-G8.git
```

Navigate into the project directory:

```bash
cd Agas-Watch-Dagohoy-Lance-G8
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Use `.env.example` as your reference and provide the required database credentials and configuration values.

**Important:** Use your own authorized Supabase database credentials. Never upload your actual `.env` file or expose passwords and secret keys on GitHub.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the prompts to create the account.

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Production Deployment

Agas-Watch is deployed using Render and uses Supabase PostgreSQL as its production database.

### Hosting Configuration

| Setting | Configuration |
|---|---|
| Hosting Provider | Render |
| Production Branch | `main` |
| Database Provider | Supabase PostgreSQL |
| Application Server | Gunicorn |
| Static File Handling | WhiteNoise |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn config.wsgi:application` |

### Deployment Steps Followed

1. Prepared the Django application for production deployment.
2. Configured production settings, including `DEBUG=False`, allowed hosts, CSRF trusted origins, and secure cookie settings.
3. Configured Supabase PostgreSQL as the production database.
4. Added required production dependencies to `requirements.txt`.
5. Configured WhiteNoise for static file serving.
6. Created `build.sh` to install dependencies, collect static files, and apply database migrations.
7. Pushed the stable application code to the GitHub `main` branch.
8. Connected the GitHub repository to Render.
9. Configured the Render build and start commands.
10. Added production environment variables through the Render dashboard.
11. Deployed the application and tested registration, login, role-based dashboards, and core application features.

### Production Environment Variables

The following variables are configured through the Render environment settings:

- `SECRET_KEY`
- `DEBUG`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `SECURE_SSL_REDIRECT`
- `SESSION_COOKIE_SECURE`
- `CSRF_COOKIE_SECURE`
- `SECURE_HSTS_SECONDS`

Actual credentials and secret values are not included in this repository.

### Build Script

The project uses `build.sh` during deployment:

```bash
#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --noinput
```

### Start Command

```bash
gunicorn config.wsgi:application
```

**Hosting Note:** The Render free instance may spin down after a period of inactivity. The first request after inactivity may take longer while the service starts.

## Automated Testing

Agas-Watch includes automated Django tests for its core application features.

Run the complete automated test suite using:

```powershell
python manage.py test --settings=config.settings_test
```

The current automated test suite has **14 passing tests**.

Run Django's system check using:

```powershell
python manage.py check
```

Check for missing model migrations using:

```powershell
python manage.py makemigrations --check --dry-run
```

## Git Branching Workflow

The project follows a feature-based Git workflow.

| Branch | Purpose |
|---|---|
| `main` | Stable and deployed version |
| `develop` | Integration branch for completed features |
| `feature/<feature-name>` | Development branch for individual features |
| `docs/<task-name>` | Documentation changes |
| `fix/<issue-name>` | Bug fixes |
| `deploy/<task-name>` | Deployment-related changes |

### Development Workflow

1. Create a feature branch from `develop`.
2. Implement and test the feature.
3. Commit and push the changes.
4. Create a Pull Request into `develop`.
5. Merge the Pull Request after reviewing and testing.
6. When the project increment is ready, create a Pull Request from `develop` into `main`.

## Repository Structure

```text
Agas-Watch-Dagohoy-Lance-G8/
│
├── accounts/
├── monitoring/
├── templates/
│   └── accounts/
├── static/
│   └── css/
├── docs/
│   ├── Agas-Watch-Dagohoy-Lance-G8-PD2.pdf
│   ├── Agas-Watch-Dagohoy-Lance-G8-PD3.pdf
│   └── Agas-Watch-Dagohoy-Lance-G8-SDD.pdf
├── manage.py
├── requirements.txt
├── build.sh
├── .env.example
├── .gitignore
└── README.md
```

## Project Documentation

Project reports and supporting documentation are stored in the `docs/` directory.

The Software Design Document (SDD) describes the implemented system, its architecture, features, database design, business rules, and deployment configuration.

## Security Notes

- Keep `.env` out of version control.
- Do not upload database passwords or secret keys.
- Keep `venv/` and `__pycache__/` out of the repository.
- Use `.env.example` to document required environment variables without exposing their actual values.
- Use dedicated test accounts for public demonstrations.

## Developer

**Dagohoy, Lance Alrhey P.**

BS Information Technology

Section: G8

## Repository

[Agas-Watch GitHub Repository](https://github.com/LanceAlrheyDagohoy/Agas-Watch-Dagohoy-Lance-G8)

## Live Application

[Agas-Watch Production Website](https://agas-watch-dagohoy-lance-g8.onrender.com/)