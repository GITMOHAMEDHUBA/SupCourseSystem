-- =====================================================================
-- 06  CHECK EVERYTHING   (run as APP_READONLY)
-- =====================================================================
SELECT 'ACADEMIC_YEARS' t, COUNT(*) n FROM academic_years          -- expect 3
UNION ALL SELECT 'FILIERES', COUNT(*) FROM filieres                -- 3
UNION ALL SELECT 'STUDENTS', COUNT(*) FROM students                -- 50
UNION ALL SELECT 'ADMINISTRATORS', COUNT(*) FROM administrators    -- 3
UNION ALL SELECT 'ENROLLMENTS', COUNT(*) FROM enrollments          -- 50
UNION ALL SELECT 'MODULES', COUNT(*) FROM modules                  -- 126
UNION ALL SELECT 'SUPPLEMENTARY_CATALOGUE', COUNT(*) FROM supplementary_catalogue;  -- 14

-- Every filiere + niveau has 14 modules (7 + 7)
SELECT filiere_id, niveau, COUNT(*) n, SUM(CASE WHEN semestre = 0 THEN 1 ELSE 0 END) s1
FROM modules GROUP BY filiere_id, niveau ORDER BY 1, 2;

-- This MUST fail with ORA-01031: insufficient privileges
DELETE FROM students;
