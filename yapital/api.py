"""Read-only fixture API. No keys, arbitrary prompts or paid routes."""

from fastapi import FastAPI

from .evaluation import evaluate
from .replay import demo

app = FastAPI(title="Yapital | Offline walkthrough", docs_url=None, redoc_url=None)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/demo")
def replay(case: int = 0):
    if case not in range(4):
        from fastapi import HTTPException

        raise HTTPException(422, "Choose a case from 0 to 3")
    return demo(case)


@app.get("/evaluation")
def results():
    return evaluate()
