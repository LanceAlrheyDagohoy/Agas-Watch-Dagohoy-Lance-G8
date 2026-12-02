# Agas-Watch
### A Crowdsourced Water Supply and Schedule Monitor

Agas-Watch is a web-based application designed to help residents of Talisay City, Cebu, monitor and report their local water supply conditions. It allows residents to submit water status reports and view community-submitted reports based on their Barangay and Zone.

The system aims to help households stay informed about water availability and plan their daily activities despite unpredictable water supply schedules.

## Project Information

| Details | Description |
|---|---|
| Project Name | Agas-Watch |
| Project Type | Web-Based Application |
| Backend | Python Django |
| Frontend | Django Templates, HTML, CSS |
| Database | Supabase PostgreSQL |
| Coverage Area | Talisay City, Cebu, Philippines |
| Development Status | Ongoing |

## Core Features

### 1. Account Management
- User registration and login.
- User authentication and logout.
- Role-based access for Residents, Zone Managers, and Administrators.
- User profile viewing and editing.

### 2. Agas Reporter
- Submit water supply reports.
- Select from three water conditions: Strong, Weak, and No Water.
- Select a Barangay and Zone.
- Add optional remarks to reports.
- Automatically record the report submission date and time.

### 3. Report History
- View previously submitted reports.
- Display reports within the preceding 24 hours.
- Edit and delete reports submitted by the logged-in resident.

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

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| Django Templates | Frontend rendering |
| HTML5 | Page structure |
| CSS3 | User interface styling |
| Supabase PostgreSQL | Database management |
| Git and GitHub | Version control and collaboration |

## Database Models

- **User** - Stores user account information, roles, and selected Zone.
- **Barangay** - Stores Barangay information within Talisay City.
- **Zone** - Stores Zones associated with each Barangay.
- **WaterReport** - Stores resident-submitted water supply reports.

The current geographical dataset contains 22 Barangays and 66 sample Zones. The sample Zone names should not be treated as verified official subdivisions.

## Project Setup

### Prerequisites

Make sure the following are installed:

- Python
- Git
- Visual Studio Code or another code editor
- Access to the Agas-Watch Supabase PostgreSQL database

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

## Git Branching Workflow

The project follows a feature-based Git workflow.

| Branch | Purpose |
|---|---|
| `main` | Stable and released version |
| `develop` | Integration branch for completed features |
| `feature/<feature-name>` | Development branch for individual features |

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
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Project Documentation

Project reports and supporting documentation are stored in the `docs/` directory.

## Security Notes

- Keep `.env` out of version control.
- Do not upload database passwords or secret keys.
- Keep `venv/` and `__pycache__/` out of the repository.
- Use `.env.example` to document required environment variables without exposing their actual values.

## Developer

**Dagohoy, Lance Alrhey P.**

BS Information Technology

Section: G8

## Repository

[Agas-Watch GitHub Repository](https://github.com/LanceAlrheyDagohoy/Agas-Watch-Dagohoy-Lance-G8)

## Running Automated Tests

Agas-Watch includes automated Django tests for its core water reporting features.

### Run the Monitoring Tests

Use the following command:

```powershell
python manage.py test monitoring --settings=config.settings_test
