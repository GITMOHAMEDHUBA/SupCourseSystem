<div align="center">

# Supplementary Course Registration System

### A web-based platform for managing university supplementary-course selections

**FastAPI · Oracle Database 19c · MySQL 8 · HTML · CSS · JavaScript**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Oracle](https://img.shields.io/badge/Academic%20DB-Oracle%2019c-F80000?logo=oracle&logoColor=white)](https://www.oracle.com/database/)
[![MySQL](https://img.shields.io/badge/Operational%20DB-MySQL%208-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)

</div>

---

## Overview

The **Supplementary Course Registration System** is a web application designed to simplify and secure the process through which university students select supplementary courses.

Students use a browser-based interface to consult and manage their course choices, while administrators can monitor the registration process. The application separates academic information from operational registration data through a **two-database architecture**:

- **Oracle Database 19c** is the academic data source. It stores information such as students, modules and the academic catalogue. The application connects through a dedicated read-only account.
- **MySQL 8** stores operational application data, including course choices, registration statuses, deadlines and login-attempt information.
- **FastAPI** provides the backend API and coordinates communication between the frontend and both databases.

> **Core business rule:** each student can select a maximum of **four supplementary courses**.

## Contents

- [Why this project?](#why-this-project)
- [Features](#features)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Database setup](#database-setup)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Run the application](#run-the-application)
- [Demo data](#demo-data)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Academic context](#academic-context)
- [Contributors](#contributors)

## Why this project?

Manual supplementary-course registration can create duplicate or inconsistent records, make it difficult to enforce selection limits, and increase the administrative effort required to monitor deadlines and registration status.

This project provides a centralized workflow supported by a web interface and relational databases. It also protects the academic source by separating it from the application's operational data.

## Features

### Student-facing workflow

- Access the registration interface through a web browser.
- Consult the supplementary-course options available in the system.
- Select up to four supplementary courses.
- Manage choices according to the configured registration status and deadline rules.

### Administration and monitoring

- Administrative login workflow.
- Registration-status and deadline management.
- Operational records of registration activity.
- Login-attempt information for monitoring.

### Database and integrity

- Oracle academic data is accessed through a read-only application account.
- MySQL stores registration and application activity.
- SQL scripts create users, tables, privileges, synonyms, triggers and an event.
- Database-level objects support consistent operational data handling.

*The precise actions available to each role depend on the current implementation and database configuration.*

## Architecture

```mermaid
flowchart TD
    U[Student / Administrator] --> FE[Web Frontend<br/>HTML · CSS · JavaScript]
    FE --> API[FastAPI Backend]
    API --> ORA[(Oracle 19c<br/>Academic data<br/>Read-only access)]
    API --> MYSQL[(MySQL 8<br/>Operational data)]
    ORA --> A[Students · Modules · Catalogue]
    MYSQL --> B[Choices · Statuses · Deadlines · Login attempts]
```

### Request lifecycle

1. A student or administrator opens the web interface.
2. The frontend communicates with the FastAPI backend.
3. The backend reads academic information from Oracle using the configured read-only account.
4. Registration operations and application activity are handled in MySQL.
5. The API returns the result to the frontend.

### Why two databases?

| Database | Responsibility | Application access |
|---|---|---|
| Oracle Database 19c | Academic records and course catalogue | Read-only |
| MySQL 8 | Registration operations and application activity | Operational read/write |

This separation helps protect the academic source data while allowing the registration application to manage its own operational records.

## Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Browser-based user interface |
| Backend | Python, FastAPI | Application logic and HTTP API |
| API server | Uvicorn | Runs the FastAPI application |
| Academic database | Oracle Database 19c | Academic source data |
| Operational database | MySQL 8.0.16+ | Registration data |
| Oracle driver | `python-oracledb` | Python-to-Oracle connectivity |
| MySQL driver | `mysql-connector-python` | Python-to-MySQL connectivity |
| Authentication | JWT | Token-based API authentication |

## Database setup

The repository contains separate SQL script collections for Oracle and MySQL. Execute each collection in the specified order and under the appropriate database account.

### Oracle — academic database

The documented setup uses an Oracle pluggable database such as `XEPDB1` or `FREEPDB1`.

| Script | Run as | Purpose |
|---|---|---|
| `01_create_users.sql` | `SYSTEM` | Creates database users |
| `02_create_tables.sql` | `ACADEMIC_OWNER` | Creates academic tables |
| `03_load_data.sql` | `ACADEMIC_OWNER` | Loads academic demo data |
| `04_grants_and_synonyms.sql` | `SYSTEM` | Configures privileges and synonyms |
| `05_set_read_only.sql` | `ACADEMIC_OWNER` | Applies read-only configuration |
| `06_verify.sql` | `APP_READONLY` | Verifies application-account access |

### MySQL — operational database

Run these commands from `database/mysql`:

```bash
mysql -u root -p --default-character-set=utf8mb4 < 01_create_database_and_user.sql
mysql -u root -p --default-character-set=utf8mb4 < 02_create_tables.sql
mysql -u root -p --default-character-set=utf8mb4 < 03_load_data.sql
mysql -u root -p --default-character-set=utf8mb4 < 04_triggers_and_event.sql
mysql -u app_user -p supplementary_registration --force < 05_verify.sql
```

The MySQL scripts create the operational schema, load demo data, and configure database triggers and an event. The verification script intentionally produces three errors as part of its checks; `--force` allows the remaining checks to continue.

Each database folder also contains `99_reset_everything.sql`. **Use reset scripts with care:** they delete database objects/data and are intended only for rebuilding the demo environment.

## Project structure

The application is located in `supplementry_course/supsystem/`:

```text
supsystem/
├── database/
│   ├── oracle/                 # Oracle users, tables, data, grants and checks
│   └── mysql/                  # MySQL schema, data, triggers, event and checks
│
└── registration_api/
    ├── app/                    # FastAPI application
    ├── frontend/
    │   └── index.html          # Web interface
    ├── data/                   # Demo data files
    ├── .env.example            # Environment configuration template
    ├── check_db.py             # Checks both database connections
    └── requirements.txt        # Python dependencies
```

## Requirements

- Python **3.10 or newer**
- MySQL **8.0.16 or newer**
- Oracle Database **19c**
- Oracle SQL Developer or SQL*Plus
- MySQL command-line client
- Git
- A modern web browser

Both database servers must be running before the application can connect successfully.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/GITMOHAMEDHUBA/SupCourseSystem.git
cd SupCourseSystem/supplementry_course/supsystem
```

### 2. Create the Oracle objects

Connect to the correct Oracle pluggable database and execute the six scripts in the order shown in the Oracle table above. Use the account specified for each script; do not run every script as the same user.

### 3. Create the MySQL objects

From the `database/mysql` directory, run the five commands in the MySQL section above. Enter passwords when prompted.

### 4. Configure the backend

From the `registration_api` directory:

**Windows PowerShell**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` using `.env.example` as the reference. Configure the Oracle and MySQL connection details, replace placeholder passwords, set a strong new JWT secret, and configure the frontend origin for your environment.

**Never commit your real `.env` file, database passwords or production secrets.**

### 5. Verify database connections

With Oracle and MySQL running, execute:

```bash
python check_db.py
```

Resolve connection errors before starting the API.

## Run the application

### 1. Start the FastAPI backend

From `registration_api`, with the virtual environment activated:

```bash
python -m uvicorn app.main:app --reload
```

- API address: `http://127.0.0.1:8000`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

### 2. Start the frontend

Open a second terminal:

```bash
cd registration_api/frontend
python -m http.server 5500
```

Open the application in your browser:

```text
http://localhost:5500
```

Keep the backend running on port `8000` while using the frontend.

## Demo data

The repository includes demonstration data:

- Administrator demo identifiers are documented in the project setup.
- Student demo records are available in `registration_api/data/oracle_50_users.xlsx`, in the `STUDENTS` sheet.
- In the current demo configuration, the date of birth is used as the demo password.

> **Demo only:** date-of-birth-based passwords are not suitable for a real university deployment. Use synthetic data for demonstrations and never publish real student records or credentials.

## Security notes

The project demonstrates database separation, restricted Oracle access, database users and privileges, JWT-based API authentication, and operational activity tracking.

Before any real-world deployment, conduct a security review. In particular:

1. Replace demo password handling with secure password hashing and a proper password-reset process.
2. Store secrets in a secure secret manager or protected deployment configuration.
3. Verify authorization checks for every protected administrative operation.
4. Review JWT expiration, signing-key rotation and token handling.
5. Enforce the four-course limit and registration rules on the server and in the database.
6. Configure HTTPS, production CORS origins, backups, logging and monitoring.
7. Use synthetic or anonymized data in development and public demonstrations.

This repository is an academic prototype/demo and should not be considered production-ready without further security and deployment work.

## Troubleshooting

| Problem | Checks |
|---|---|
| `check_db.py` cannot connect | Confirm Oracle and MySQL are running and `.env` contains correct connection settings. |
| API stays at “Waiting for application startup” | Check database availability and the MySQL host; the documented local value is `127.0.0.1`. |
| Frontend shows `Failed to fetch` | Confirm the API is running, then check CORS and `FRONTEND_ORIGIN` in `.env`. |
| Oracle login fails | Verify the pluggable database service, username, password and grants. |
| MySQL login fails | Verify host, database name, application user and privileges. |
| Frontend cannot reach the API | Keep the API on port `8000` and verify the frontend origin. |

When diagnosing a problem, run `python check_db.py` first to separate database connectivity issues from frontend/API issues.

## Academic context

Developed as an academic database and web-application project within the **Master d’Excellence SIIA** program at the **Faculté Polydisciplinaire de Khouribga, Université Sultan Moulay Slimane, Morocco**.

The project applies relational database concepts, Oracle user and privilege management, controlled data access, SQL scripting and web-based application development to a university registration use case.

## Contributors

| Contributor |
|---|
| **Youssef EL MADANI** |
| **Mohamed ELYASINI** |

**Repository:** [GITMOHAMEDHUBA / SupCourseSystem](https://github.com/GITMOHAMEDHUBA/SupCourseSystem)

**Application source:** [`supplementry_course/supsystem`](https://github.com/GITMOHAMEDHUBA/SupCourseSystem/tree/main/supplementry_course/supsystem)

---

<div align="center">

**Built for learning, database administration and better academic registration workflows.**

</div>
