-- =====================================================================
-- 04  READ-ONLY ACCESS FOR THE API   (run as SYSTEM, in the same PDB)
-- app_readonly gets SELECT only. The synonyms let the API write
-- "FROM STUDENTS" without the owner's name.
-- =====================================================================
GRANT SELECT ON academic_owner.academic_years          TO app_readonly;
GRANT SELECT ON academic_owner.filieres                TO app_readonly;
GRANT SELECT ON academic_owner.students                TO app_readonly;
GRANT SELECT ON academic_owner.administrators          TO app_readonly;
GRANT SELECT ON academic_owner.enrollments             TO app_readonly;
GRANT SELECT ON academic_owner.modules                 TO app_readonly;
GRANT SELECT ON academic_owner.supplementary_catalogue TO app_readonly;

CREATE OR REPLACE SYNONYM app_readonly.academic_years           FOR academic_owner.academic_years;
CREATE OR REPLACE SYNONYM app_readonly.filieres                 FOR academic_owner.filieres;
CREATE OR REPLACE SYNONYM app_readonly.students                 FOR academic_owner.students;
CREATE OR REPLACE SYNONYM app_readonly.administrators           FOR academic_owner.administrators;
CREATE OR REPLACE SYNONYM app_readonly.enrollments              FOR academic_owner.enrollments;
CREATE OR REPLACE SYNONYM app_readonly.modules                  FOR academic_owner.modules;
CREATE OR REPLACE SYNONYM app_readonly.supplementary_catalogue  FOR academic_owner.supplementary_catalogue;
