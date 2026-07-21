from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from google.api_core.exceptions import AlreadyExists


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(KeyError)
    async def key_error_handler(request: Request, exc: KeyError):
        detail = str(exc).strip("'\"")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": detail})

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})

    @app.exception_handler(AlreadyExists)
    async def already_exists_handler(request: Request, exc: AlreadyExists):
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})
