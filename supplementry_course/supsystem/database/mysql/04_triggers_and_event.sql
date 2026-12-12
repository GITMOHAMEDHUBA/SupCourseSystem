-- =====================================================================
-- 04  SECOND LAYER OF PROTECTION      (run as root, AFTER the data is loaded)
-- Even if someone writes to the tables without the API, MySQL refuses:
--   - any insert, update or delete after the deadline
--   - a 5th supplementary course
-- Plus a daily job: after the deadline, IN_PROGRESS becomes CONFIRMED.
-- =====================================================================
USE supplementary_registration;

DELIMITER $$

CREATE TRIGGER trg_sup_before_insert BEFORE INSERT ON SUP_REGISTRATIONS
FOR EACH ROW
BEGIN
  DECLARE v_deadline DATE;
  DECLARE v_count INT;
  SELECT MAX(DEADLINE_DATE) INTO v_deadline FROM REGISTRATION_DEADLINES
   WHERE ACADEMIC_YEAR = NEW.ACADEMIC_YEAR AND FILIERE_ID = NEW.FILIERE_ID;
  IF v_deadline IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Registration deadline not set';
  END IF;
  IF CURDATE() > v_deadline THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Deadline passed: changes are not allowed';
  END IF;
  SELECT COUNT(*) INTO v_count FROM SUP_REGISTRATIONS
   WHERE MASSAR_ID = NEW.MASSAR_ID AND ACADEMIC_YEAR = NEW.ACADEMIC_YEAR;
  IF v_count >= 4 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Maximum of 4 supplementary courses reached';
  END IF;
END$$

CREATE TRIGGER trg_sup_before_update BEFORE UPDATE ON SUP_REGISTRATIONS
FOR EACH ROW
BEGIN
  DECLARE v_deadline DATE;
  SELECT MAX(DEADLINE_DATE) INTO v_deadline FROM REGISTRATION_DEADLINES
   WHERE ACADEMIC_YEAR = OLD.ACADEMIC_YEAR AND FILIERE_ID = OLD.FILIERE_ID;
  IF v_deadline IS NULL OR CURDATE() > v_deadline THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Deadline passed: changes are not allowed';
  END IF;
END$$

CREATE TRIGGER trg_sup_before_delete BEFORE DELETE ON SUP_REGISTRATIONS
FOR EACH ROW
BEGIN
  DECLARE v_deadline DATE;
  SELECT MAX(DEADLINE_DATE) INTO v_deadline FROM REGISTRATION_DEADLINES
   WHERE ACADEMIC_YEAR = OLD.ACADEMIC_YEAR AND FILIERE_ID = OLD.FILIERE_ID;
  IF v_deadline IS NULL OR CURDATE() > v_deadline THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Deadline passed: changes are not allowed';
  END IF;
END$$

DELIMITER ;

-- Daily job (needs the event scheduler: run  SET PERSIST event_scheduler = ON;  as root)
CREATE EVENT IF NOT EXISTS ev_confirm_after_deadline
ON SCHEDULE EVERY 1 DAY STARTS (CURRENT_DATE + INTERVAL 1 DAY + INTERVAL 5 MINUTE)
DO
  UPDATE REGISTRATION_STATUS s
  JOIN (SELECT DISTINCT r.MASSAR_ID, r.ACADEMIC_YEAR, d.DEADLINE_DATE
        FROM SUP_REGISTRATIONS r
        JOIN REGISTRATION_DEADLINES d
          ON d.ACADEMIC_YEAR = r.ACADEMIC_YEAR AND d.FILIERE_ID = r.FILIERE_ID
        WHERE d.DEADLINE_DATE < CURDATE()) x
    ON x.MASSAR_ID = s.MASSAR_ID AND x.ACADEMIC_YEAR = s.ACADEMIC_YEAR
  SET s.STATUS = 'CONFIRMED', s.STATUS_DATE = x.DEADLINE_DATE
  WHERE s.STATUS = 'IN_PROGRESS';

SET PERSIST event_scheduler = ON;
