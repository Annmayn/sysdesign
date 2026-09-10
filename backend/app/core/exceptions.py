from fastapi import HTTPException


class UserAlreadyExistsException(HTTPException):
    def __init__(self) -> None:
        self.detail = "User already exists"
        self.status_code = 400


class EmailPasswordNotMatchException(HTTPException):
    def __init__(self) -> None:
        self.detail = "Email and password does not match"
        self.status_code = 400


class NotFoundException(HTTPException):
    def __init__(self, entity_type: str, entity: str) -> None:
        self.detail = f"{entity_type} {entity} not found"
        self.status_code = 404


class UnauthorizedException(HTTPException):
    def __init__(self) -> None:
        self.detail = "Unauthorized"
        self.status_code = 401


class AlreadyExistsException(HTTPException):
    def __init__(self, entity_type: str, entity: str) -> None:
        self.detail = f"{entity_type} {entity} already exists"
        self.status_code = 400
