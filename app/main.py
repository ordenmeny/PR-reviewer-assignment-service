from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.pull_requests import router as pull_requests_router
from app.api.stats import router as stats_router
from app.api.teams import router as teams_router
from app.api.users import router as users_router
from app.errors import AppError

app = FastAPI(title="PR Reviewer Assignment Service", version="1.0.0")


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(teams_router)
app.include_router(users_router)
app.include_router(pull_requests_router)
app.include_router(stats_router)
