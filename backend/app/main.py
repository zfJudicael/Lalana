from fastapi import FastAPI

from app.core.database import engine, Base
from app.api import conversation

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Lalana", version="1.0.0")

app.include_router(conversation.router)
