from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_request

app = FastAPI(title="AI Multi-Agent Zoo Guide")

class Query(BaseModel):
    text: str

@app.get("/")
def root():
    return {"status": "ok", "service": "AI Multi-Agent Zoo Guide"}

@app.post("/ask")
def ask(q: Query):
    result = run_request(q.text)
    return result
