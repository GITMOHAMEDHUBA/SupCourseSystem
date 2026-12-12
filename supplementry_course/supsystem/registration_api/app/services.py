"""Business rules. Oracle = academic data (read only). MySQL = registrations."""
import csv
import io
from collections import Counter
from datetime import date, datetime, timedelta

from . import clock, config
from .db import IntegrityViolation, mysql_query, mysql_tx, oracle_query
from .errors import RuleError

INVALID = "Invalid ID or date of birth"


def as_date(v):
    return v.date() if isinstance(v, datetime) else v


# ============================================================ Oracle reads
def current_year() -> str:
    rows = oracle_query("SELECT ACADEMIC_YEAR FROM ACADEMIC_YEARS "
                        "WHERE :today BETWEEN START_DATE AND END_DATE", {"today": clock.today()})
    if rows:
        return rows[0]["ACADEMIC_YEAR"]
    return oracle_query("SELECT MAX(ACADEMIC_YEAR) AS ACADEMIC_YEAR FROM ACADEMIC_YEARS")[0]["ACADEMIC_YEAR"]


def get_student(massar_id: str) -> dict | None:
    r = oracle_query("SELECT MASSAR_ID, NOM, PRENOM, DATE_NAISSANCE, EMAIL FROM STUDENTS "
                     "WHERE MASSAR_ID = :id", {"id": massar_id})
    return r[0] if r else None


def get_admin(admin_id: str) -> dict | None:
    r = oracle_query("SELECT ADMIN_ID, NOM, PRENOM, DATE_NAISSANCE, EMAIL, FILIERE_ID, ACADEMIC_YEAR "
                     "FROM ADMINISTRATORS WHERE ADMIN_ID = :id", {"id": admin_id})
    return r[0] if r else None


def get_enrollment(massar_id: str, year: str) -> dict | None:
    r = oracle_query("SELECT e.MASSAR_ID, e.ACADEMIC_YEAR, e.FILIERE_ID, f.FILIERE, e.NIVEAU "
                     "FROM ENROLLMENTS e JOIN FILIERES f ON f.FILIERE_ID = e.FILIERE_ID "
                     "WHERE e.MASSAR_ID = :id AND e.ACADEMIC_YEAR = :y", {"id": massar_id, "y": year})
    return r[0] if r else None


def core_modules(filiere: str, niveau: str, year: str) -> list[dict]:
    return oracle_query("SELECT MODULE_CODE, SUBJECT_CODE, SEMESTRE, MODULE_NAME FROM MODULES "
                        "WHERE FILIERE_ID = :f AND NIVEAU = :n AND ACADEMIC_YEAR = :y "
                        "ORDER BY SEMESTRE, MODULE_CODE", {"f": filiere, "n": niveau, "y": year})


def catalogue() -> list[dict]:
    return oracle_query("SELECT SUBJECT_CODE, MODULE_NAME FROM SUPPLEMENTARY_CATALOGUE ORDER BY MODULE_NAME")


# ============================================================ contexts (who is calling)
def student_context(massar_id: str) -> dict:
    year = current_year()
    enr = get_enrollment(massar_id, year)
    if enr is None:
        raise RuleError(403, f"No enrollment found for academic year {year}")
    return {"massar_id": massar_id, "year": year, "filiere_id": enr["FILIERE_ID"],
            "filiere": enr["FILIERE"], "niveau": enr["NIVEAU"]}


def admin_context(admin_id: str) -> dict:
    adm = get_admin(admin_id)
    if adm is None:
        raise RuleError(403, "Unknown administrator")
    return {"admin_id": adm["ADMIN_ID"], "filiere_id": adm["FILIERE_ID"], "year": current_year()}


# ============================================================ login
def _check_lock(uid: str) -> None:
    rows = mysql_query("SELECT LOCKED_UNTIL FROM LOGIN_ATTEMPTS WHERE USER_ID = %s", (uid,))
    until = rows[0]["LOCKED_UNTIL"] if rows else None
    if until is None:
        return
    if until > clock.now():
        minutes = int((until - clock.now()).total_seconds() // 60) + 1
        raise RuleError(429, f"Too many attempts. Try again in {minutes} minute(s).")
    with mysql_tx() as tx:     # lock finished: start again from zero
        tx.execute("UPDATE LOGIN_ATTEMPTS SET FAILED_COUNT = 0, LOCKED_UNTIL = NULL WHERE USER_ID = %s", (uid,))


def _register_failure(uid: str) -> None:
    now = clock.now()
    with mysql_tx() as tx:
        rows = tx.query("SELECT FAILED_COUNT FROM LOGIN_ATTEMPTS WHERE USER_ID = %s", (uid,))
        count = (rows[0]["FAILED_COUNT"] if rows else 0) + 1
        until = now + timedelta(minutes=config.LOCK_MINUTES) if count >= config.MAX_FAILED_LOGINS else None
        if rows:
            tx.execute("UPDATE LOGIN_ATTEMPTS SET FAILED_COUNT = %s, LOCKED_UNTIL = %s, LAST_ATTEMPT = %s "
                       "WHERE USER_ID = %s", (count, until, now, uid))
        else:
            tx.execute("INSERT INTO LOGIN_ATTEMPTS (USER_ID, FAILED_COUNT, LOCKED_UNTIL, LAST_ATTEMPT) "
                       "VALUES (%s, %s, %s, %s)", (uid, count, until, now))
    # raise only after the transaction is committed, otherwise the count would be rolled back
    if until is not None:
        raise RuleError(429, f"Too many attempts. Locked for {config.LOCK_MINUTES} minutes.")
    raise RuleError(401, INVALID)


def login(user_id: str, dob: date) -> dict:
    uid = user_id.strip().upper()
    _check_lock(uid)
    student = get_student(uid)
    admin = None if student else get_admin(uid)
    person = student or admin
    if person is None or as_date(person["DATE_NAISSANCE"]) != dob:
        _register_failure(uid)                      # always raises
    year = current_year()
    info = {"user_id": uid, "name": f"{person['PRENOM']} {person['NOM']}", "academic_year": year}
    if student:
        enr = get_enrollment(uid, year)
        if enr is None:
            raise RuleError(403, f"No enrollment found for academic year {year}")
        info.update(role="STUDENT", filiere=enr["FILIERE"], niveau=enr["NIVEAU"])
    else:
        info.update(role="ADMIN", filiere_id=admin["FILIERE_ID"])
    with mysql_tx() as tx:
        tx.execute("UPDATE LOGIN_ATTEMPTS SET FAILED_COUNT = 0, LOCKED_UNTIL = NULL WHERE USER_ID = %s", (uid,))
    return info


# ============================================================ MySQL reads
def get_deadline(year: str, filiere: str) -> date | None:
    r = mysql_query("SELECT DEADLINE_DATE FROM REGISTRATION_DEADLINES "
                    "WHERE ACADEMIC_YEAR = %s AND FILIERE_ID = %s", (year, filiere))
    return as_date(r[0]["DEADLINE_DATE"]) if r else None


def deadline_passed(deadline: date | None) -> bool:
    return deadline is not None and clock.today() > deadline


def my_choices(massar_id: str, year: str) -> list[dict]:
    return mysql_query("SELECT SUBJECT_CODE, CHOIX_NO, CREATED_AT FROM SUP_REGISTRATIONS "
                       "WHERE MASSAR_ID = %s AND ACADEMIC_YEAR = %s ORDER BY CHOIX_NO", (massar_id, year))


def my_status(massar_id: str, year: str) -> dict:
    r = mysql_query("SELECT STATUS, STATUS_DATE FROM REGISTRATION_STATUS "
                    "WHERE MASSAR_ID = %s AND ACADEMIC_YEAR = %s", (massar_id, year))
    return {"STATUS": r[0]["STATUS"], "STATUS_DATE": as_date(r[0]["STATUS_DATE"])} if r else \
        {"STATUS": "NOT_CONFIRMED", "STATUS_DATE": None}


# ============================================================ status rules
def status_for(n: int) -> str:
    """4 courses = CONFIRMED, 1 to 3 = IN_PROGRESS, 0 = NOT_CONFIRMED."""
    if n >= config.MAX_CHOICES:
        return "CONFIRMED"
    return "IN_PROGRESS" if n > 0 else "NOT_CONFIRMED"


def apply_deadline_rule(year: str, filiere: str) -> None:
    """After the deadline, every IN_PROGRESS student of the filière becomes CONFIRMED."""
    deadline = get_deadline(year, filiere)
    if not deadline_passed(deadline):
        return
    with mysql_tx() as tx:
        tx.execute("UPDATE REGISTRATION_STATUS SET STATUS = 'CONFIRMED', STATUS_DATE = %s "
                   "WHERE ACADEMIC_YEAR = %s AND STATUS = 'IN_PROGRESS' AND MASSAR_ID IN "
                   "(SELECT MASSAR_ID FROM SUP_REGISTRATIONS WHERE ACADEMIC_YEAR = %s AND FILIERE_ID = %s)",
                   (deadline, year, year, filiere))


def _set_status(tx, massar_id: str, year: str, n: int) -> None:
    exists = tx.query("SELECT STATUS FROM REGISTRATION_STATUS WHERE MASSAR_ID = %s AND ACADEMIC_YEAR = %s",
                      (massar_id, year))
    if exists:
        tx.execute("UPDATE REGISTRATION_STATUS SET STATUS = %s, STATUS_DATE = %s "
                   "WHERE MASSAR_ID = %s AND ACADEMIC_YEAR = %s", (status_for(n), clock.today(), massar_id, year))
    else:
        tx.execute("INSERT INTO REGISTRATION_STATUS (MASSAR_ID, ACADEMIC_YEAR, STATUS, STATUS_DATE) "
                   "VALUES (%s, %s, %s, %s)", (massar_id, year, status_for(n), clock.today()))


def _log(tx, massar_id, year, subject, action, result, reason=None) -> None:
    tx.execute("INSERT INTO REGISTRATION_LOG (MASSAR_ID, ACADEMIC_YEAR, SUBJECT_CODE, ACTION, RESULT, REASON, LOG_DATE) "
               "VALUES (%s, %s, %s, %s, %s, %s, %s)", (massar_id, year, subject, action, result, reason, clock.now()))


def _reject(ctx: dict, subject, action: str, reason: str, code: int = 400):
    with mysql_tx() as tx:                      # the rejection is saved in its own transaction
        _log(tx, ctx["massar_id"], ctx["year"], subject, action, "REJECTED", reason)
    raise RuleError(code, reason)


# ============================================================ student actions
def add_choice(ctx: dict, subject: str) -> dict:
    subject = subject.strip().upper()
    massar, year = ctx["massar_id"], ctx["year"]
    deadline = get_deadline(year, ctx["filiere_id"])
    if deadline is None:
        _reject(ctx, subject, "ADD", "Registration deadline not set by the administration", 403)
    if deadline_passed(deadline):
        _reject(ctx, subject, "ADD", f"Deadline passed ({deadline}): changes are no longer allowed", 403)
    if subject not in {c["SUBJECT_CODE"] for c in catalogue()}:
        _reject(ctx, subject, "ADD", "This course is not in the authorized catalogue", 400)
    core = core_modules(ctx["filiere_id"], ctx["niveau"], year)
    if subject in {m["SUBJECT_CODE"] for m in core}:
        _reject(ctx, subject, "ADD", "This course is already one of your core modules", 400)
    current = my_choices(massar, year)
    if subject in {c["SUBJECT_CODE"] for c in current}:
        _reject(ctx, subject, "ADD", "Course already selected (duplicate)", 409)
    if len(current) >= config.MAX_CHOICES:
        _reject(ctx, subject, "ADD", "Maximum of 4 supplementary courses reached", 400)
    if len(core) + len(current) + 1 > config.MAX_TOTAL:
        _reject(ctx, subject, "ADD", "Maximum of 18 courses per year exceeded", 400)
    choix_no = min(set(range(1, config.MAX_CHOICES + 1)) - {c["CHOIX_NO"] for c in current})
    try:
        with mysql_tx() as tx:
            _set_status(tx, massar, year, len(current) + 1)      # also creates the status row
            tx.execute("INSERT INTO SUP_REGISTRATIONS (MASSAR_ID, ACADEMIC_YEAR, FILIERE_ID, SUBJECT_CODE, "
                       "CHOIX_NO, CREATED_AT) VALUES (%s, %s, %s, %s, %s, %s)",
                       (massar, year, ctx["filiere_id"], subject, choix_no, clock.now()))
            _log(tx, massar, year, subject, "ADD", "ACCEPTED", f"Choice {choix_no} saved")
    except IntegrityViolation:
        _reject(ctx, subject, "ADD", "Conflicting or duplicate selection", 409)
    return choices_overview(ctx)


def remove_choice(ctx: dict, subject: str) -> dict:
    subject = subject.strip().upper()
    massar, year = ctx["massar_id"], ctx["year"]
    deadline = get_deadline(year, ctx["filiere_id"])
    if deadline is None or deadline_passed(deadline):
        _reject(ctx, subject, "REMOVE", "Deadline passed: changes are no longer allowed", 403)
    current = my_choices(massar, year)
    if subject not in {c["SUBJECT_CODE"] for c in current}:
        _reject(ctx, subject, "REMOVE", "This course is not in your selection", 404)
    with mysql_tx() as tx:
        tx.execute("DELETE FROM SUP_REGISTRATIONS WHERE MASSAR_ID = %s AND ACADEMIC_YEAR = %s "
                   "AND SUBJECT_CODE = %s", (massar, year, subject))
        _set_status(tx, massar, year, len(current) - 1)
        _log(tx, massar, year, subject, "REMOVE", "ACCEPTED")
    return choices_overview(ctx)


def choices_overview(ctx: dict) -> dict:
    apply_deadline_rule(ctx["year"], ctx["filiere_id"])
    names = {c["SUBJECT_CODE"]: c["MODULE_NAME"] for c in catalogue()}
    current = my_choices(ctx["massar_id"], ctx["year"])
    status = my_status(ctx["massar_id"], ctx["year"])
    deadline = get_deadline(ctx["year"], ctx["filiere_id"])
    core_n = len(core_modules(ctx["filiere_id"], ctx["niveau"], ctx["year"]))
    return {"academic_year": ctx["year"], "status": status["STATUS"], "status_date": status["STATUS_DATE"],
            "deadline": deadline, "deadline_passed": deadline_passed(deadline),
            "choices": [{"choix_no": c["CHOIX_NO"], "subject_code": c["SUBJECT_CODE"],
                         "name": names.get(c["SUBJECT_CODE"]), "created_at": c["CREATED_AT"]} for c in current],
            "remaining": config.MAX_CHOICES - len(current),
            "total_modules": core_n + len(current), "max_modules": config.MAX_TOTAL}


# ============================================================ admin
def filiere_rows(filiere: str, year: str) -> list[dict]:
    """Students of one filière (Oracle) merged with their registrations (MySQL)."""
    apply_deadline_rule(year, filiere)
    students = oracle_query("SELECT s.MASSAR_ID, s.NOM, s.PRENOM, s.EMAIL, e.NIVEAU "
                            "FROM STUDENTS s JOIN ENROLLMENTS e ON e.MASSAR_ID = s.MASSAR_ID "
                            "WHERE e.FILIERE_ID = :f AND e.ACADEMIC_YEAR = :y ORDER BY s.NOM, s.PRENOM",
                            {"f": filiere, "y": year})
    status = {r["MASSAR_ID"]: r for r in mysql_query(
        "SELECT MASSAR_ID, STATUS, STATUS_DATE FROM REGISTRATION_STATUS WHERE ACADEMIC_YEAR = %s", (year,))}
    courses: dict[str, list[str]] = {}
    for r in mysql_query("SELECT MASSAR_ID, SUBJECT_CODE FROM SUP_REGISTRATIONS "
                         "WHERE ACADEMIC_YEAR = %s AND FILIERE_ID = %s ORDER BY CHOIX_NO", (year, filiere)):
        courses.setdefault(r["MASSAR_ID"], []).append(r["SUBJECT_CODE"])
    rows = []
    for s in students:
        st = status.get(s["MASSAR_ID"])
        rows.append({"massar_id": s["MASSAR_ID"], "nom": s["NOM"], "prenom": s["PRENOM"], "email": s["EMAIL"],
                     "niveau": s["NIVEAU"], "status": st["STATUS"] if st else "NOT_CONFIRMED",
                     "status_date": as_date(st["STATUS_DATE"]) if st else None,
                     "courses": courses.get(s["MASSAR_ID"], [])})
    return rows


def list_students(ctx: dict, niveau=None, status=None, subject_code=None) -> list[dict]:
    rows = filiere_rows(ctx["filiere_id"], ctx["year"])
    if niveau:
        rows = [r for r in rows if r["niveau"] == niveau.upper()]
    if status:
        rows = [r for r in rows if r["status"] == status.upper()]
    if subject_code:
        rows = [r for r in rows if subject_code.upper() in r["courses"]]
    return rows


def statistics(ctx: dict) -> dict:
    rows = filiere_rows(ctx["filiere_id"], ctx["year"])
    names = {c["SUBJECT_CODE"]: c["MODULE_NAME"] for c in catalogue()}
    per_course = Counter(c for r in rows for c in r["courses"])
    by_status = Counter(r["status"] for r in rows)
    per_count = Counter(len(r["courses"]) for r in rows)
    niveaux = sorted({r["niveau"] for r in rows})
    return {"academic_year": ctx["year"], "filiere_id": ctx["filiere_id"],
            "totals": {"students": len(rows), "started": sum(1 for r in rows if r["courses"]),
                       "confirmed": by_status["CONFIRMED"], "in_progress": by_status["IN_PROGRESS"],
                       "not_confirmed": by_status["NOT_CONFIRMED"],
                       "total_choices": sum(len(r["courses"]) for r in rows)},
            "per_course": [{"subject_code": c, "name": n, "count": per_course.get(c, 0)} for c, n in names.items()],
            "per_niveau": [{"niveau": n, "students": sum(1 for r in rows if r["niveau"] == n),
                            "confirmed": sum(1 for r in rows if r["niveau"] == n and r["status"] == "CONFIRMED")}
                           for n in niveaux],
            "courses_per_student": {str(k): per_count.get(k, 0) for k in range(5)}}


def deadline_info(ctx: dict) -> dict:
    d = get_deadline(ctx["year"], ctx["filiere_id"])
    return {"academic_year": ctx["year"], "filiere_id": ctx["filiere_id"],
            "deadline_date": d, "closed": deadline_passed(d)}


def set_deadline(ctx: dict, new_date: date) -> dict:
    """Set or change the deadline. A future date reopens a closed registration."""
    with mysql_tx() as tx:
        exists = tx.query("SELECT DEADLINE_DATE FROM REGISTRATION_DEADLINES "
                          "WHERE ACADEMIC_YEAR = %s AND FILIERE_ID = %s", (ctx["year"], ctx["filiere_id"]))
        if exists:
            tx.execute("UPDATE REGISTRATION_DEADLINES SET DEADLINE_DATE = %s, SET_BY_ADMIN_ID = %s "
                       "WHERE ACADEMIC_YEAR = %s AND FILIERE_ID = %s",
                       (new_date, ctx["admin_id"], ctx["year"], ctx["filiere_id"]))
        else:
            tx.execute("INSERT INTO REGISTRATION_DEADLINES (ACADEMIC_YEAR, FILIERE_ID, DEADLINE_DATE, SET_BY_ADMIN_ID) "
                       "VALUES (%s, %s, %s, %s)", (ctx["year"], ctx["filiere_id"], new_date, ctx["admin_id"]))
    return deadline_info(ctx)


def export_csv_text(ctx: dict) -> str:
    names = {c["SUBJECT_CODE"]: c["MODULE_NAME"] for c in catalogue()}
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Academic year", "Massar ID", "Nom", "Prenom", "Email", "Filiere", "Niveau",
                "Status", "Status date", "Supplementary courses"])
    for r in filiere_rows(ctx["filiere_id"], ctx["year"]):
        w.writerow([ctx["year"], r["massar_id"], r["nom"], r["prenom"], r["email"], ctx["filiere_id"],
                    r["niveau"], r["status"], r["status_date"] or "",
                    " | ".join(names.get(c, c) for c in r["courses"])])
    return "\ufeff" + out.getvalue()      # BOM so Excel reads accents correctly
