-- =====================================================================
-- 01  CREATE THE TWO ORACLE USERS (a user = a schema in Oracle)
-- Run as SYSTEM, connected to the pluggable database:
--     Oracle XE 21c   -> service XEPDB1
--     Oracle Free 23  -> service FREEPDB1
-- (do NOT run it in the root container CDB$ROOT)
-- Change both passwords before running.
-- =====================================================================

-- Owner of the tables: loads the data, nobody else uses it
CREATE USER academic_owner IDENTIFIED BY "ChangeMe_Owner_1"
  DEFAULT TABLESPACE users
  QUOTA UNLIMITED ON users;
GRANT CREATE SESSION, CREATE TABLE TO academic_owner;

-- User of the API: can only connect and read
CREATE USER app_readonly IDENTIFIED BY "ChangeMe_ReadOnly_1";
GRANT CREATE SESSION TO app_readonly;
