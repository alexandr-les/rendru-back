import logging

from fastapi import FastAPI

from app.controllers import api_router
from app.controllers.mapping import register_exception_handlers
from app.logging import setup_logging

setup_logging()

logger = logging.getLogger("app")

app = FastAPI(title="RendruBack")
register_exception_handlers(app)
app.include_router(api_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
