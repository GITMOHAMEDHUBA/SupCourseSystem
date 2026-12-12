# Supplementary Course Registration

Web app where students pick up to 4 supplementary courses and administrators follow the registrations.
FastAPI backend, plain HTML/JS frontend, two databases:

- **Oracle** holds the academic data (students, modules, catalogue). The API only reads it.
- **MySQL** holds the working data (choices, statuses, deadlines, login attempts).

```
database/oracle/        Oracle scripts, run in order 01 to 06
database/mysql/         MySQL scripts, run in order 01 to 05
registration_api/
  app/                  FastAPI code
  frontend/index.html   the web page
  data/                 the same demo data as Excel files
  .env.example          settings template
  check_db.py           tests both database connections
```

## Requirements
Python 3.10+, MySQL 8.0.16+, Oracle XE 21c or Oracle Free 23ai.

## 1. Create the databases
Each folder has numbered scripts. The default passwords in them are placeholders (`ChangeMe_...`): change them, and use the same values in `.env`.

**Oracle** (SQL Developer or sqlplus, connected to the pluggable database `XEPDB1` or `FREEPDB1`):

| Script | Run as |
|---|---|
| `01_create_users.sql` | SYSTEM |
| `02_create_tables.sql`, `03_load_data.sql` | ACADEMIC_OWNER |
| `04_grants_and_synonyms.sql` | SYSTEM |
| `05_set_read_only.sql` | ACADEMIC_OWNER |
| `06_verify.sql` | APP_READONLY |

**MySQL** (from inside `database/mysql`):

```
mysql -u root -p --default-character-set=utf8mb4 < 01_create_database_and_user.sql
mysql -u root -p --default-character-set=utf8mb4 < 02_create_tables.sql
mysql -u root -p --default-character-set=utf8mb4 < 03_load_data.sql
mysql -u root -p --default-character-set=utf8mb4 < 04_triggers_and_event.sql
mysql -u app_user -p supplementary_registration --force < 05_verify.sql
```
(`--force` keeps going after the 3 errors that `05_verify.sql` produces on purpose.)
`99_reset_everything.sql` in each folder deletes everything so you can start again.

## 2. Configure and run the API
```
cd registration_api
python -m venv venv
venv\Scripts\activate            (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env           (Linux/macOS: cp .env.example .env)
```
Edit `.env` with your passwords and a new `JWT_SECRET`, then check the databases and start the server:
```
python check_db.py
python -m uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

## 3. Run the frontend
In a second terminal:
```
cd registration_api/frontend
python -m http.server 5500
```
Open http://localhost:5500. The API must be running on port 8000.
If the page shows "Failed to fetch", add the exact address from your browser's address bar to `FRONTEND_ORIGIN` in `.env`.

## Demo logins
The date of birth is the password.
- Admin: `ADM-CS01` / `1980-05-12` (also `ADM-MG01` / `1978-11-03`, `ADM-EC01` / `1982-02-27`)
- Students: see the STUDENTS sheet of `registration_api/data/oracle_50_users.xlsx`

All data is demo data. Do not load real student data into a public copy.

## Troubleshooting
- Server stuck on "Waiting for application startup": make sure `MYSQL_HOST=127.0.0.1` and that MySQL and Oracle are running.
- "Failed to fetch" in the browser: CORS, see step 3.
- Run `python check_db.py` first whenever something fails.

## Security notes
Login is only ID plus birth date, which is fine for a demo but weak for real use. Before exposing this on the internet, add rate limiting, HTTPS and a stronger login. Never commit `.env`.
