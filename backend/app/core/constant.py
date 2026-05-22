from schemas.user import UserRole

PERMISSION_MAPPING = {
    UserRole.ADMIN: {"user:all"},
    UserRole.EDITOR: {"user:create", "product:create", "product:update", "product:get"},
}
