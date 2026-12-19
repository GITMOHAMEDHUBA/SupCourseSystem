
<div align="center">

# 🎓 Supplementary Course Registration System

### A Web-Based Platform for University Supplementary Course Management

**FastAPI · Oracle Database 19c · MySQL 8 · HTML · CSS · JavaScript**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle-Database%2019c-F80000?logo=oracle&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![Project](https://img.shields.io/badge/Project-Academic%20System-6C63FF)

</div>

---

## 📌 Project Overview

The **Supplementary Course Registration System** is a web-based application designed to simplify, organize, and secure the supplementary course registration process within a university environment.

The platform provides students with a digital interface to consult and manage their supplementary course selections, while administrators can monitor registration activities and manage the registration process.

The system is built around a **two-database architecture**, combining Oracle Database 19c and MySQL 8, with a Python FastAPI backend.

### 🎯 Main Objective

To replace a manual registration workflow with a centralized digital solution that improves data consistency, registration management, accessibility, and administrative monitoring.

> **Business Rule:** Each student can select a maximum of four supplementary courses from the authorized course catalogue.

---

## 🚀 Key Features

### 👨‍🎓 Student Module

- Student authentication.
- Access to supplementary course information.
- Selection of supplementary courses.
- Maximum of four course selections per student.
- Management of registration choices according to configured rules.
- Registration status handling.

### 🛠️ Administration Module

- Administrative authentication.
- Registration monitoring.
- Registration status management.
- Deadline management.
- Login-attempt tracking.
- Operational activity logging.

### 🗄️ Database Management

- Oracle Database integration.
- MySQL operational database.
- Separation of academic and transactional data.
- Database users and privilege management.
- Read-only access to academic Oracle data.
- SQL scripts for database initialization and verification.
- Database triggers and scheduled event configuration.

---

## 🏗️ System Architecture

The application follows a layered architecture connecting the web interface, backend API, and two relational databases.

```mermaid
flowchart TD
    A[Student / Administrator] --> B[Web Frontend]
    B --> C[FastAPI Backend]

    C --> D[(Oracle Database 19c)]
    C --> E[(MySQL Database 8)]

    D --> F[Academic Information]
    F --> G[Students]
    F --> H[Modules]
    F --> I[Course Catalogue]

    E --> J[Operational Information]
    J --> K[Registrations]
    J --> L[Registration Status]
    J --> M[Deadlines]
    J --> N[Login Attempts]
```

### Database Responsibilities

| Database | Responsibility |
|---|---|
| Oracle Database 19c | Academic information and supplementary course catalogue |
| MySQL 8 | Registration operations and application-related data |

**Oracle Database:** Used as the academic data source through a dedicated read-only application account.

**MySQL Database:** Used to manage operational registration records, statuses, deadlines, and application activity.

This separation helps protect academic information while allowing the web application to manage registration operations independently.

---

## 💻 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API and backend framework |
| Uvicorn | ASGI application server |
| Oracle Database 19c | Academic database |
| MySQL 8 | Operational database |
| python-oracledb | Oracle connectivity |
| mysql-connector-python | MySQL connectivity |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| JavaScript | Frontend interactions |
| JWT | Token-based authentication |
| Git & GitHub | Version control and collaboration |

---

## 🗂️ Project Structure

```text
supsystem/
│
├── database/
│   │
│   ├── oracle/
│   │   ├── 01_create_users.sql
│   │   ├── 02_create_tables.sql
│   │   ├── 03_load_data.sql
│   │   ├── 04_grants_and_synonyms.sql
│   │   ├── 05_set_read_only.sql
│   │   ├── 06_verify.sql
│   │   └── 99_reset_everything.sql
│   │
│   └── mysql/
│       ├── 01_create_database_and_user.sql
│       ├── 02_create_tables.sql
│       ├── 03_load_data.sql
│       ├── 04_triggers_and_event.sql
│       ├── 05_verify.sql
│       └── 99_reset_everything.sql
│
└── registration_api/
    │
    ├── app/
    │
    ├── frontend/
    │   └── index.html
    │
    ├── data/
    │
    ├── .env.example
    ├── check_db.py
    └── requirements.txt
```

---

## ⚙️ Installation & Configuration

### 1. Prerequisites

Make sure the following software is installed:

- Python 3.10 or newer
- Oracle Database 19c
- MySQL 8.0.16 or newer
- Oracle SQL Developer or SQL*Plus
- MySQL Command Line Client
- Git
- Modern web browser

### 2. Clone the Repository

```bash
git clone https://github.com/GITMOHAMEDHUBA/SupCourseSystem.git

cd SupCourseSystem/supplementry_course/supsystem
```

### 3. Oracle Database Configuration

Execute the Oracle SQL scripts in the following order:

| Script | Execution Account |
|---|---|
| `01_create_users.sql` | SYSTEM |
| `02_create_tables.sql` | ACADEMIC_OWNER |
| `03_load_data.sql` | ACADEMIC_OWNER |
| `04_grants_and_synonyms.sql` | SYSTEM |
| `05_set_read_only.sql` | ACADEMIC_OWNER |
| `06_verify.sql` | APP_READONLY |

Make sure to connect to the correct Oracle pluggable database before executing the scripts.

### 4. MySQL Database Configuration

Navigate to the MySQL scripts directory:

```bash
cd database/mysql
```

Execute the scripts:

```bash
mysql -u root -p --default-character-set=utf8mb4 < 01_create_database_and_user.sql

mysql -u root -p --default-character-set=utf8mb4 < 02_create_tables.sql

mysql -u root -p --default-character-set=utf8mb4 < 03_load_data.sql

mysql -u root -p --default-character-set=utf8mb4 < 04_triggers_and_event.sql

mysql -u app_user -p supplementary_registration --force < 05_verify.sql
```

The verification script intentionally produces three errors as part of its checks; `--force` allows the remaining checks to continue.

### 5. Python Environment Setup

Navigate to the backend directory:

```bash
cd registration_api
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create the environment configuration file:

```powershell
Copy-Item .env.example .env
```

Configure the database connection settings and application variables inside `.env`.

**Important:** Never upload real database passwords, JWT secrets, or production credentials to GitHub.

---

## ▶️ Running the Application

### 1. Verify Database Connections

Make sure both database servers are running, then execute:

```bash
python check_db.py
```

### 2. Start the Backend API

```bash
python -m uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Start the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open your browser:

```text
http://localhost:5500
```

---

## 🔐 Security Considerations

The project demonstrates several database and application security concepts:

- Dedicated database users.
- Restricted Oracle read-only access.
- Database privilege management.
- JWT-based API authentication.
- Registration activity tracking.
- Login-attempt monitoring.
- Environment-based configuration.

### Production Recommendations

Before deploying the system in a real university environment:

1. Replace demo password handling with secure password hashing.
2. Use strong secrets and protected environment variables.
3. Implement comprehensive role-based authorization.
4. Configure HTTPS.
5. Review JWT expiration and token management.
6. Enforce registration limits on the backend and database.
7. Configure backups and monitoring.
8. Avoid exposing real student information.

> This repository is an academic prototype and requires additional security and deployment validation before production use.

---

## 🧪 Demo Environment

The repository includes demonstration data to facilitate testing.

- Student demo records are available in `registration_api/data/oracle_50_users.xlsx`, under the `STUDENTS` sheet.
- Administrator demo identifiers are documented in the project setup.
- The current demo configuration uses the date of birth as a demo password.

**Note:** Date-of-birth-based passwords are for demonstration only and must not be used in a real deployment.

---

## 🔧 Troubleshooting

| Problem | Possible Solution |
|---|---|
| Database connection failed | Check Oracle/MySQL services and `.env` settings. |
| API startup issue | Verify database availability and backend configuration. |
| Failed to fetch | Check API availability and CORS configuration. |
| Oracle authentication error | Verify Oracle service, user and privileges. |
| MySQL authentication error | Verify database credentials and user permissions. |
| Frontend cannot access API | Check the backend URL and frontend origin. |

---

## 🎓 Academic Context

This project was developed within the framework of the:

**Master d’Excellence SIIA**  
Faculté Polydisciplinaire de Khouribga  
Université Sultan Moulay Slimane  
Morocco

The project focuses on practical database administration, relational database integration, SQL development, access control, and web application engineering.

---

## 👥 Project Contributors

| Name | Role |
|---|---|
| **Youssef EL MADANI** | Project Contributor |
| **Mohamed ELYASINI** | Project Contributor |

---

## 📂 Repository

**GitHub Repository:**

[SupCourseSystem](https://github.com/GITMOHAMEDHUBA/SupCourseSystem)

**Main Application Directory:**

[supplementry_course/supsystem](https://github.com/GITMOHAMEDHUBA/SupCourseSystem/tree/main/supplementry_course/supsystem)

---

<div align="center">

### 🚀 Supplementary Course Registration System

**Academic Database Administration & Web Development Project**

*Designed to make university supplementary-course registration more organized, secure, and manageable.*

</div>
