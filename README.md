# Agas-Watch (Django) - Account Feature

A Django full-stack starter for the Agas-Watch project. The frontend uses Django templates and the database is PostgreSQL.

## Included
- Resident registration (public registration always creates a Resident)
- Login and logout
- Resident and Zone Manager dashboards
- Role-based dashboard access protection
- Users can view and edit only their own profile
- PostgreSQL configuration through `.env`
- Django admin for creating/managing Zone Manager accounts

## Requirements
- Python 3.10+
- PostgreSQL
- Git

## Windows setup
1. Open this folder in VS Code.
2. Open Terminal > New Terminal.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt:

   ```cmd
   venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Create a PostgreSQL database named `agas_watch` using pgAdmin or psql.
6. Copy `.env.example` to `.env` and enter your PostgreSQL password and a new secret key.
7. Run migrations:

   ```bash
   python manage.py makemigrations accounts
   python manage.py migrate
   ```

8. Create the first administrator:

   ```bash
   python manage.py createsuperuser
   ```

9. Start the development server:

   ```bash
   python manage.py runserver
   ```

10. Open http://127.0.0.1:8000/

## Create a Zone Manager
1. Sign in at http://127.0.0.1:8000/admin/ using the superuser account.
2. Open **Users** and select the account you want to promote.
3. Change **Role** to `Zone Manager`, then save.
4. That user can now access the Zone Manager dashboard after logging in.

The public registration form deliberately creates Resident accounts only. Do not let public visitors choose an administrative role.

## GitHub
Create a **Public** repository named using your instructor's format, for example:
`Agas-Watch-Dagohoy-LanceAlrhey-G08`

Then, from this project folder:

```bash
git init
git add .
git commit -m "Initial Django project setup"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Never commit `.env`. Check `git status` before pushing.

## Important
- `AUTH_USER_MODEL` is configured before the first migration. Do not change the custom user model after creating production data.
- The starter uses Django's password hashing and session authentication.
- The Account Feature does not yet implement barangays, zones, water reports, alerts, or maps. Those belong to later project phases.
- This is a development setup. Before deployment, set `DEBUG=False`, configure secure production secrets and HTTPS, and use a production-ready server.
