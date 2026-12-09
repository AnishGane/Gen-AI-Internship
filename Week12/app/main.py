from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from Week12.app.api.routes import router
from Week12.app.core.errors import AppError
from Week12.app.core.logging import setup_logging

setup_logging()
app = FastAPI(title="Internship Knowledge Copilot", version="0.1.0")

@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code,
                        content={"detail": exc.message, "code": exc.code})

app.include_router(router)