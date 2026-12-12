-- =====================================================================
-- 02  CREATE THE 7 TABLES   (run as ACADEMIC_OWNER)
-- =====================================================================
CREATE TABLE academic_years (
  academic_year  VARCHAR2(9)  NOT NULL,
  start_date     DATE         NOT NULL,
  end_date       DATE         NOT NULL,
  CONSTRAINT pk_academic_years PRIMARY KEY (academic_year),
  CONSTRAINT ck_year_dates CHECK (end_date > start_date)
);

CREATE TABLE filieres (
  filiere_id  VARCHAR2(5)   NOT NULL,
  filiere     VARCHAR2(50)  NOT NULL,
  CONSTRAINT pk_filieres PRIMARY KEY (filiere_id)
);

CREATE TABLE students (
  massar_id       VARCHAR2(20)  NOT NULL,
  nom             VARCHAR2(50)  NOT NULL,
  prenom          VARCHAR2(50)  NOT NULL,
  date_naissance  DATE          NOT NULL,
  email           VARCHAR2(100) NOT NULL,
  CONSTRAINT pk_students PRIMARY KEY (massar_id),
  CONSTRAINT uq_students_email UNIQUE (email)
);

CREATE TABLE administrators (
  admin_id        VARCHAR2(20)  NOT NULL,
  nom             VARCHAR2(50)  NOT NULL,
  prenom          VARCHAR2(50)  NOT NULL,
  date_naissance  DATE          NOT NULL,
  email           VARCHAR2(100) NOT NULL,
  filiere_id      VARCHAR2(5)   NOT NULL,   -- the filiere this admin manages
  academic_year   VARCHAR2(9)   NOT NULL,
  CONSTRAINT pk_administrators PRIMARY KEY (admin_id),
  CONSTRAINT uq_admins_email UNIQUE (email),
  CONSTRAINT fk_admin_filiere FOREIGN KEY (filiere_id) REFERENCES filieres (filiere_id),
  CONSTRAINT fk_admin_year FOREIGN KEY (academic_year) REFERENCES academic_years (academic_year)
);

CREATE TABLE enrollments (
  massar_id      VARCHAR2(20) NOT NULL,
  academic_year  VARCHAR2(9)  NOT NULL,
  filiere_id     VARCHAR2(5)  NOT NULL,
  niveau         VARCHAR2(2)  NOT NULL,
  CONSTRAINT pk_enrollments PRIMARY KEY (massar_id, academic_year),
  CONSTRAINT fk_enr_student FOREIGN KEY (massar_id) REFERENCES students (massar_id),
  CONSTRAINT fk_enr_year FOREIGN KEY (academic_year) REFERENCES academic_years (academic_year),
  CONSTRAINT fk_enr_filiere FOREIGN KEY (filiere_id) REFERENCES filieres (filiere_id),
  CONSTRAINT ck_enr_niveau CHECK (niveau IN ('L3','M1','M2'))
);

CREATE TABLE modules (
  module_code    VARCHAR2(20) NOT NULL,   -- e.g. CS-M1-S1-MO1
  subject_code   VARCHAR2(10) NOT NULL,   -- same code as the supplementary catalogue for the same subject
  filiere_id     VARCHAR2(5)  NOT NULL,
  niveau         VARCHAR2(2)  NOT NULL,
  academic_year  VARCHAR2(9)  NOT NULL,
  semestre       NUMBER(1)    NOT NULL,   -- 0 = semester 1, 1 = semester 2
  module_name    VARCHAR2(80) NOT NULL,
  CONSTRAINT pk_modules PRIMARY KEY (module_code, academic_year),
  CONSTRAINT fk_mod_filiere FOREIGN KEY (filiere_id) REFERENCES filieres (filiere_id),
  CONSTRAINT fk_mod_year FOREIGN KEY (academic_year) REFERENCES academic_years (academic_year),
  CONSTRAINT ck_mod_niveau CHECK (niveau IN ('L3','M1','M2')),
  CONSTRAINT ck_mod_semestre CHECK (semestre IN (0,1))
);

CREATE TABLE supplementary_catalogue (
  subject_code  VARCHAR2(10) NOT NULL,
  module_name   VARCHAR2(80) NOT NULL,
  CONSTRAINT pk_supp_catalogue PRIMARY KEY (subject_code)
);

-- Indexes used by the API queries
CREATE INDEX ix_modules_lookup ON modules (filiere_id, niveau, academic_year);
CREATE INDEX ix_modules_subject ON modules (subject_code);
CREATE INDEX ix_enroll_filiere ON enrollments (filiere_id, academic_year);
