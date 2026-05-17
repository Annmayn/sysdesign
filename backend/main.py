from fastapi import FastAPI

from app.api.router import router
from core.exception_handlers import exception_handler

app = FastAPI()
app.include_router(router)

app.add_exception_handler(Exception, exception_handler)
