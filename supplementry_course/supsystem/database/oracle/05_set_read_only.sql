-- =====================================================================
-- 05  LOCK THE TABLES   (run as ACADEMIC_OWNER, after the data is loaded)
-- Even the owner can no longer insert, update or delete.
-- To reload data later, switch back:  ALTER TABLE students READ WRITE;
-- =====================================================================
ALTER TABLE academic_years           READ ONLY;
ALTER TABLE filieres                 READ ONLY;
ALTER TABLE students                 READ ONLY;
ALTER TABLE administrators           READ ONLY;
ALTER TABLE enrollments              READ ONLY;
ALTER TABLE modules                  READ ONLY;
ALTER TABLE supplementary_catalogue  READ ONLY;
