from datetime import date

from fastapi import APIRouter
from pydantic import BaseModel, Field

from .. import services
from ..security import create_token

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginIn(BaseModel):
    user_id: str = Field(min_length=3, max_length=20)     # Massar ID or admin ID
    date_naissance: date                                   # YYYY-MM-DD


@router.post("/login")
def login(body: LoginIn):
    info = services.login(body.user_id, body.date_naissance)
    info["token"] = create_token(info["user_id"], info["role"])
    return info
