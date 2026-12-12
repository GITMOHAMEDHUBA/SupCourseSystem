from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from .. import services
from ..security import current_user

router = APIRouter(prefix="/student", tags=["student"])


def student_ctx(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "STUDENT":
        raise HTTPException(403, "Students only")
    return services.student_context(user["sub"])


class ChoiceIn(BaseModel):
    subject_code: str = Field(min_length=2, max_length=10)


@router.get("/profile")
def profile(ctx: dict = Depends(student_ctx)):
    s = services.get_student(ctx["massar_id"])
    return {"massar_id": s["MASSAR_ID"], "nom": s["NOM"], "prenom": s["PRENOM"],
            "date_naissance": services.as_date(s["DATE_NAISSANCE"]), "email": s["EMAIL"],
            "filiere": ctx["filiere"], "niveau": ctx["niveau"], "academic_year": ctx["year"]}


@router.get("/core-modules")
def core_modules(semestre: int | None = Query(None, ge=0, le=1), ctx: dict = Depends(student_ctx)):
    """The 14 core modules (0 = semester 1, 1 = semester 2)."""
    mods = services.core_modules(ctx["filiere_id"], ctx["niveau"], ctx["year"])
    if semestre is not None:
        mods = [m for m in mods if m["SEMESTRE"] == semestre]
    return [{"module_code": m["MODULE_CODE"], "subject_code": m["SUBJECT_CODE"],
             "semestre": m["SEMESTRE"], "name": m["MODULE_NAME"]} for m in mods]


@router.get("/catalogue")
def catalogue(ctx: dict = Depends(student_ctx)):
    core = {m["SUBJECT_CODE"] for m in services.core_modules(ctx["filiere_id"], ctx["niveau"], ctx["year"])}
    chosen = {c["SUBJECT_CODE"] for c in services.my_choices(ctx["massar_id"], ctx["year"])}
    return [{"subject_code": c["SUBJECT_CODE"], "name": c["MODULE_NAME"],
             "already_core": c["SUBJECT_CODE"] in core, "already_chosen": c["SUBJECT_CODE"] in chosen,
             "eligible": c["SUBJECT_CODE"] not in core and c["SUBJECT_CODE"] not in chosen}
            for c in services.catalogue()]


@router.get("/choices")
def my_choices(ctx: dict = Depends(student_ctx)):
    return services.choices_overview(ctx)


@router.post("/choices", status_code=201)
def add_choice(body: ChoiceIn, ctx: dict = Depends(student_ctx)):
    return services.add_choice(ctx, body.subject_code)


@router.delete("/choices/{subject_code}")
def remove_choice(subject_code: str, ctx: dict = Depends(student_ctx)):
    return services.remove_choice(ctx, subject_code)
