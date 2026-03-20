from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.custom import SportsAPIException


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SportsAPIException)
    async def sports_api_exception_handler(
        request: Request, exc: SportsAPIException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )
