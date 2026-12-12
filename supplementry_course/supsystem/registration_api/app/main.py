from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import config
from .db import close_pools, init_pools
from .errors import RuleError
from .routers import admin, auth, student


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_pools()
    yield
    close_pools()


app = FastAPI(title="Supplementary Course Registration API", version="1.1", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.FRONTEND_ORIGINS,
                   allow_methods=["GET", "POST", "PUT", "DELETE"],
                   allow_headers=["Authorization", "Content-Type"])
app.include_router(auth.router)
app.include_router(student.router)
app.include_router(admin.router)


@app.exception_handler(RuleError)
async def rule_error_handler(request: Request, exc: RuleError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.message})


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}
