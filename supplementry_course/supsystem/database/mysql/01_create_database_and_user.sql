-- =====================================================================
-- 01  CREATE THE DATABASE AND THE API USER      (run as root)
--     mysql -u root -p --default-character-set=utf8mb4
-- Change the password before running.
-- =====================================================================
CREATE DATABASE IF NOT EXISTS supplementary_registration
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'app_user'@'localhost' IDENTIFIED BY 'ChangeMe_MySQL_1';

-- The API reads and writes data, but cannot create or drop tables
GRANT SELECT, INSERT, UPDATE, DELETE ON supplementary_registration.* TO 'app_user'@'localhost';
FLUSH PRIVILEGES;
