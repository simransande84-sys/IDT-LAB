# FabPlanner - Window & Door Fabrication System

A production-ready Django application for optimizing material lists, cost quotation, and cutting algorithms for window and door fabrication companies.

## Setup Instructions (Local Development)

### 1. Prerequisites
Ensure you have the following installed on your machine:
- Python 3.10+
- pip (Python package installer)

### 2. Setup Virtual Environment
Create and activate an isolated Python environment:
**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```
**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install the required packages.
```bash
pip install django djangorestframework reportlab pandas openpyxl
```

### 4. Apply Database Migrations
Initialize the SQLite database. Note that the Django commands need to be run where `manage.py` is located.
```bash
cd fab_system # (or if manage.py is in the root alongside venv, stay in the root)
python manage.py makemigrations
python manage.py migrate
```

### 5. Seed the Database
We have included a custom management command to load sample Profiles, Glass types, Hardware, and Rule sets so you can start testing immediately without data entry.
```bash
python manage.py seed_data
```
*(This automatically creates a superuser account: **Username:** `admin` | **Password:** `admin123`)*

### 6. Run the Local Server
Start the development server:
```bash
python manage.py runserver
```

### 7. Application Access
- **Frontend Dashboard:** Navigate to `http://127.0.0.1:8000/`
- **Django Admin Panel:** Navigate to `http://127.0.0.1:8000/admin/`

Login using `admin` / `admin123`.

---
*Created per request for professional window/door fabrication quotation.*
