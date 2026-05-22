class EmailExistsException(Exception):
    def __init__(self, email: str) -> None:
        super().__init__(f"{email} already exists")
        self.email = email


class EmailPasswordNotMatchException(Exception):
    def __init__(self) -> None:
        super().__init__("Email and password does not match")


class NotFoundException(Exception):
    def __init__(self, entity_type: str, entity: str) -> None:
        super().__init__(f"{entity_type} {entity} not found")
        self.entity = entity
        self.entity_type = entity_type


class UnauthorizedException(Exception):
    def __init__(self) -> None:
        super().__init__("Unauthorized")
