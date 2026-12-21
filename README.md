# 3-Tier Expense Tracker Web Application

A full-stack, containerized Expense Tracker built from scratch using **Python (Flask)**, **MySQL 8.0**, **Nginx**, and **Docker Compose**, deployed on **AWS EC2**.

---

## Architecture Overview

This application follows a **3-tier microservices architecture** connected over an isolated Docker bridge network (`app_net`):

```text
[Client Browser :80]
        │
        ▼
[Tier 1: Presentation]  ──► Nginx Reverse Proxy (nginx:alpine)
        │
        ▼  (http://web:5000)
[Tier 2: Application]   ──► Python Flask + Gunicorn (python:3.11-slim)
        │
        ▼  (mysql://db:3306)
[Tier 3: Data]          ──► MySQL 8.0 + Persistent Volume (mysql_data)
```

### How Each Tier Works
1. **Presentation Tier (`nginx`):** Listens on public port `80`, forwards incoming HTTP requests internally to the backend container, and preserves visitor IP headers.
2. **Application Tier (`web`):** Handles user registration/authentication (`PBKDF2` password hashing), session cookies, and user-isolated expense CRUD operations.
3. **Data Tier (`db`):** Stores relational tables (`users`, `categories`, `expenses`), auto-seeds initial schema via `/docker-entrypoint-initdb.d/init.sql`, and persists records across container rebuilds using a named Docker volume.

---

## Project Structure

```text
expense-tracker-fullstack/
├── .env.example            # Template for required environment variables
├── .gitignore              # Excludes .env and Python cache files
├── Dockerfile              # Lightweight Python 3.11-slim + Gunicorn build
├── docker-compose.yml      # Multi-container orchestration with healthchecks
├── db/
│   └── init.sql            # MySQL database schema & default categories
├── nginx/
│   └── default.conf        # Reverse proxy routing configuration
├── screenshots/
│   ├── Login page.png      # Sign-in UI preview
│   └── Main dashboard.png  # Expense dashboard UI preview
└── app/
    ├── app.py              # Flask routes, auth decorators & SQL queries
    ├── requirements.txt    # Python dependencies
    ├── static/
    │   └── style.css       # Custom minimalist Slate & Indigo UI
    └── templates/
        ├── login.html
        ├── register.html
        └── dashboard.html
```

---

## Quick Start (Local or AWS EC2)

### 1. Clone the Repository
```bash
git clone https://github.com/eshantsharma001/expense-tracker-fullstack.git
cd expense-tracker-fullstack
```

### 2. Configure Environment Variables
```bash
cp .env.example .env
```
*(Update `MYSQL_ROOT_PASSWORD` and `SECRET_KEY` inside `.env` before deploying to production.)*

### 3. Build and Start All Containers
```bash
docker compose up -d --build
```

### 4. Verify & Access the App
```bash
docker ps
```
Open **`http://localhost`** (or **`http://<YOUR_EC2_PUBLIC_IP>`**) in your browser, register a new account, and start tracking expenses.

---

## Screenshots

### Login Page
![Login Page](screenshots/Login%20page.png)

### Expense Tracker Dashboard
![Main Dashboard](screenshots/Main%20dashboard.png)
