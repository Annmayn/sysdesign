from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import router
from app.core.database import close_redis, dispose_engine
from app.core.exception_handlers import exception_handler


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await close_redis()
    await dispose_engine()


app = FastAPI(lifespan=lifespan)
app.include_router(router)

app.add_exception_handler(Exception, exception_handler)
