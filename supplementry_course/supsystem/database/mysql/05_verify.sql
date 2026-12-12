-- =====================================================================
-- 05  CHECK EVERYTHING      (run as app_user)
--     mysql -u app_user -p supplementary_registration < 05_verify.sql
-- =====================================================================
SELECT 'LOGIN_ATTEMPTS' AS tbl, COUNT(*) AS n FROM LOGIN_ATTEMPTS            -- expect 4
UNION ALL SELECT 'REGISTRATION_DEADLINES', COUNT(*) FROM REGISTRATION_DEADLINES   -- 3
UNION ALL SELECT 'REGISTRATION_STATUS', COUNT(*) FROM REGISTRATION_STATUS         -- 50
UNION ALL SELECT 'SUP_REGISTRATIONS', COUNT(*) FROM SUP_REGISTRATIONS             -- 129
UNION ALL SELECT 'REGISTRATION_LOG', COUNT(*) FROM REGISTRATION_LOG;              -- 159

SELECT STATUS, COUNT(*) AS n FROM REGISTRATION_STATUS GROUP BY STATUS;

-- Each of these MUST fail with an error:
-- (1) choice number 5  -> CHECK constraint violated
INSERT INTO SUP_REGISTRATIONS (MASSAR_ID, ACADEMIC_YEAR, FILIERE_ID, SUBJECT_CODE, CHOIX_NO)
SELECT MASSAR_ID, ACADEMIC_YEAR, FILIERE_ID, 'ZZ1', 5 FROM SUP_REGISTRATIONS LIMIT 1;
-- (2) copy of an existing row -> duplicate entry / trigger refusal
INSERT INTO SUP_REGISTRATIONS (MASSAR_ID, ACADEMIC_YEAR, FILIERE_ID, SUBJECT_CODE, CHOIX_NO)
SELECT MASSAR_ID, ACADEMIC_YEAR, FILIERE_ID, SUBJECT_CODE, CHOIX_NO FROM SUP_REGISTRATIONS LIMIT 1;
-- (3) delete in a filiere whose deadline has passed (Economics) -> trigger refusal
DELETE FROM SUP_REGISTRATIONS WHERE FILIERE_ID = 'EC' LIMIT 1;
