from fastapi import Request, status
from fastapi.responses import Response, JSONResponse

from app.core.exceptions import (
    UserAlreadyExistsException,
    EmailPasswordNotMatchException,
    NotFoundException,
    UnauthorizedException,
)


def exception_handler(request: Request, exc: Exception) -> Response:
    match exc:
        case UserAlreadyExistsException() | EmailPasswordNotMatchException():
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": f"{exc}"},
            )
        case NotFoundException():
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"error": f"{exc}"},
            )
        case UnauthorizedException():
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": f"{exc}"},
            )
        case _:
            return JSONResponse(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                content={"error": f"Internal server error: {exc}"},
            )
