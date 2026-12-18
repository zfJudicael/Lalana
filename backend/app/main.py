from fastapi import FastAPI

from app.core.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Lalana", version="1.0.0")

@app.get("/")
def read_root():
    return {"Hello": "World"}