import os
import sys
import faulthandler

# If anything hangs, print exactly where it is stuck after 20 seconds and quit.
faulthandler.dump_traceback_later(20, exit=True)

from dotenv import load_dotenv

load_dotenv()

print("Folder:", os.getcwd(), flush=True)
print("MYSQL_HOST =", repr(os.getenv("MYSQL_HOST")), flush=True)
print("MYSQL_PORT =", repr(os.getenv("MYSQL_PORT")), flush=True)
print("MYSQL_USER =", repr(os.getenv("MYSQL_USER")), flush=True)
print("MYSQL_DATABASE =", repr(os.getenv("MYSQL_DATABASE")), flush=True)
print(flush=True)

# ---------------- MySQL ----------------
print("Testing MySQL...", flush=True)
try:
    import mysql.connector
    print("  mysql.connector imported (version %s)" % mysql.connector.__version__, flush=True)

    c = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        connection_timeout=5,
        use_pure=True,  # avoids the C extension, which can hang on some Windows setups
    )
    print("MySQL OK", flush=True)
    c.close()
except Exception as e:
    print("MySQL FAILED:", e, flush=True)

print(flush=True)

# ---------------- Oracle ----------------
print("Testing Oracle...", flush=True)
try:
    import oracledb
    print("  oracledb imported (version %s)" % oracledb.__version__, flush=True)

    c = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN"),
        tcp_connect_timeout=5,
    )
    print("Oracle OK", flush=True)
    c.close()
except Exception as e:
    print("Oracle FAILED:", e, flush=True)

# Finished without hanging, so turn the watchdog off.
faulthandler.cancel_dump_traceback_later()
print("\nDone.", flush=True)
