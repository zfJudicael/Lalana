from fastapi import FastAPI

app = FastAPI(title="Lalana", version="1.0.0")

@app.get("/")
def read_root():
    return {"Hello": "World"}