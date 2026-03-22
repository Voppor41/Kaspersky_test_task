from fastapi import FastAPI
from api.router import api_router

app = FastAPI(title="Word Frequency Service")

app.include_router(api_router)

@app.get("/")
def health_check():
    return {"status": "working", "message": "I am alive!"}