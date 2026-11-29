"""HTTP/API layer only. Business logic lives in agent/ and data access in agent/data.py."""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent.data import DataStore
from agent.graph import build_graph
from agent.llm import build_chat_model

BASE_DIR = Path(__file__).resolve().parent
store = DataStore(BASE_DIR / "data")
graph = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global graph
    store.load()
    graph = build_graph(store, build_chat_model())
    yield

app = FastAPI(title="Sankalp Channel Risk Workbench", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "public"), name="static")

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1500)

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "public" / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "data_loaded": store.loaded, "datasets": store.dataset_status(),
            "llm_configured": bool(__import__("os").getenv("OPENROUTER_API_KEY"))}

@app.get("/api/summary")
def summary():
    if not store.loaded:
        raise HTTPException(503, "Data has not loaded")
    return store.summary()

@app.get("/api/claims/{claim_no}")
def claim_detail(claim_no: str):
    result = store.claim_lookup(claim_no)
    if not result:
        raise HTTPException(404, "Claim not found in supplied extract")
    return result

@app.get("/api/inventory/risks")
def inventory_risks(limit: int = 100):
    if not store.loaded:
        raise HTTPException(503, "Data has not loaded")
    return {"items": store.inventory_risks(limit=max(1, min(limit, 500)))}

@app.post("/api/ask")
def ask(req: AskRequest):
    if graph is None:
        raise HTTPException(503, "Agent is not ready")
    try:
        result = graph.invoke({"question": req.question, "messages": [], "evidence": [], "answer": ""})
        return {"answer": result.get("answer", "No answer generated."),
                "evidence": result.get("evidence", [])}
    except Exception as exc:
        raise HTTPException(500, f"Request failed safely: {type(exc).__name__}")
