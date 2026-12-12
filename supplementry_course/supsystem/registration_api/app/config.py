import os
from dotenv import load_dotenv

load_dotenv()

ORACLE_USER = os.getenv("ORACLE_USER", "")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD", "")
ORACLE_DSN = os.getenv("ORACLE_DSN", "")

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "")

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "2"))
FRONTEND_ORIGINS = [o.strip() for o in os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:5500,http://127.0.0.1:5500,http://localhost:8080,http://127.0.0.1:8080").split(",") if o.strip()]

MAX_CHOICES = 4
CORE_COUNT = 14
MAX_TOTAL = 18
MAX_FAILED_LOGINS = 3
LOCK_MINUTES = 15
