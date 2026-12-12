"""Database layer: Oracle (read-only, SELECT only) + MySQL (working data).

SQL written elsewhere uses :name binds for Oracle and %s for MySQL.
"""
from contextlib import contextmanager

import mysql.connector.pooling
import oracledb

from . import config

_ora_pool = None
_my_pool = None


class IntegrityViolation(Exception):
    """Duplicate key, CHECK or foreign key refused by the database."""


# ------------------------------------------------------------ start / stop
def init_pools():
    global _ora_pool, _my_pool
    _ora_pool = oracledb.create_pool(user=config.ORACLE_USER, password=config.ORACLE_PASSWORD,
                                     dsn=config.ORACLE_DSN, min=1, max=5, increment=1,
                                     tcp_connect_timeout=5)
    _my_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="registration", pool_size=5, host=config.MYSQL_HOST, port=config.MYSQL_PORT,
        user=config.MYSQL_USER, password=config.MYSQL_PASSWORD, database=config.MYSQL_DATABASE,
        use_pure=True, connection_timeout=5)  # pure-Python driver: the C extension crashes on some Windows setups


def close_pools():
    if _ora_pool is not None:
        _ora_pool.close()


# ------------------------------------------------------------ Oracle (read only)
def oracle_query(sql: str, params: dict | None = None) -> list[dict]:
    if not sql.lstrip().upper().startswith("SELECT"):
        raise RuntimeError("Oracle is read-only: only SELECT is allowed")
    conn = _ora_pool.acquire()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or {})
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        _ora_pool.release(conn)


# ------------------------------------------------------------ MySQL (working data)
class Tx:
    """One MySQL transaction: query() reads, execute() writes."""

    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.cursor(dictionary=True)

    def _run(self, sql: str, params):
        try:
            self.cur.execute(sql, params)
        except mysql.connector.IntegrityError as e:
            raise IntegrityViolation(str(e)) from e

    def query(self, sql: str, params=()) -> list[dict]:
        self._run(sql, params)
        return self.cur.fetchall()

    def execute(self, sql: str, params=()) -> None:
        self._run(sql, params)


@contextmanager
def mysql_tx():
    conn = _my_pool.get_connection()
    try:
        yield Tx(conn)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def mysql_query(sql: str, params=()) -> list[dict]:
    with mysql_tx() as tx:
        return tx.query(sql, params)
