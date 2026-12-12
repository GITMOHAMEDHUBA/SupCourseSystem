from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from .. import services
from ..security import current_user

router = APIRouter(prefix="/admin", tags=["admin"])


def admin_ctx(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "ADMIN":
        raise HTTPException(403, "Administrators only")
    return services.admin_context(user["sub"])


class DeadlineIn(BaseModel):
    deadline_date: date


@router.get("/students")
def students(niveau: str | None = None, status: str | None = None,
             subject_code: str | None = None, ctx: dict = Depends(admin_ctx)):
    return services.list_students(ctx, niveau, status, subject_code)


@router.get("/statistics")
def statistics(ctx: dict = Depends(admin_ctx)):
    return services.statistics(ctx)


@router.get("/deadline")
def get_deadline(ctx: dict = Depends(admin_ctx)):
    return services.deadline_info(ctx)


@router.put("/deadline")
def set_deadline(body: DeadlineIn, ctx: dict = Depends(admin_ctx)):
    return services.set_deadline(ctx, body.deadline_date)


@router.get("/export")
def export_csv(ctx: dict = Depends(admin_ctx)):
    return StreamingResponse(
        iter([services.export_csv_text(ctx)]), media_type="text/csv",
        headers={"Content-Disposition":
                 f'attachment; filename="registrations_{ctx["filiere_id"]}_{ctx["year"]}.csv"'})
