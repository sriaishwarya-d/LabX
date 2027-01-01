# LabX — Python Edition

A starter Python/Flask implementation of LabX, a smart laboratory monitoring dashboard.

## Technology
- Python 3.10+
- Flask
- SQLite
- HTML, CSS and JavaScript for the browser interface

## Run on Windows

1. Install Python 3.10 or later.
2. Open this folder in VS Code.
3. Open Terminal and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

4. Open http://127.0.0.1:5000

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | admin | LabX@2026 |
| Faculty | faculty1 | Faculty@123 |
| Technician | tech1 | Tech@123 |
| Student | student1 | Student@123 |

**Important:** Demo passwords are for local testing only. Change them before deployment. Set `LABX_SECRET_KEY` to a secure random value and never commit `.env` or the database.

## Included in this starter
- Login and role-based page access
- Four labs and 200 seeded PC records
- Lab and PC status overview
- Maintenance request submission and technician status updates
- Faculty/admin approval list

## Not yet connected to physical lab PCs
This is a working web-app starter with sample data. It does not yet include Windows PC monitoring agents, barcode scanner integration, automatic student identity mapping, email activation/reset, or live session tracking. Those require separate deployment and integration with the college's systems.

## Database
The SQLite database is created automatically at `instance/labx.db` on first run. It is excluded from Git by `.gitignore`.
