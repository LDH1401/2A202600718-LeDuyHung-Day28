# api-gateway/main.py
from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator
import httpx, os, time

app = FastAPI(title="AI Platform API Gateway")
Instrumentator().instrument(app).expose(app)  # Integration 9: Prometheus /metrics

# VLLM_URL is empty when the Kaggle GPU tunnel is not connected.
# In that case the gateway degrades gracefully and returns a local fallback answer.
VLLM_URL = os.environ.get("VLLM_URL", "").strip()
QDRANT_URL = os.environ.get("QDRANT_URL", "http://qdrant:6333")
MODEL_NAME = os.environ.get("MODEL_NAME", "Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4")


class ChatRequest(BaseModel):
    """Missing `query` -> FastAPI returns 422 automatically (Integration 8 contract)."""
    query: str
    embedding: list[float] | None = None


async def vector_search(embedding):
    """Integration: API Gateway -> Qdrant. Degrades to empty context if Qdrant is down."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.post(
                f"{QDRANT_URL}/collections/documents/points/search",
                json={"vector": embedding or [0.0] * 384, "limit": 3},
            )
            return resp.json().get("result", [])
    except Exception:
        return []  # graceful degradation: vector store unavailable


async def llm_infer(prompt: str):
    """Integration: API Gateway -> vLLM (Kaggle). Returns None if unavailable."""
    if not VLLM_URL:
        return None
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{VLLM_URL}/v1/chat/completions",
                json={
                    "model": MODEL_NAME,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            data = resp.json()
            return data["choices"][0]["message"]["content"], data.get("model", MODEL_NAME)
    except Exception:
        return None  # graceful degradation: LLM backend unavailable


@app.post("/api/v1/chat")
async def chat(req: ChatRequest):
    start = time.time()

    # 1. Vector search (RAG context)
    context = await vector_search(req.embedding)

    # 2. LLM inference
    prompt = f"Context: {context}\n\nQuery: {req.query}"
    llm = await llm_infer(prompt)

    if llm is None:
        # Fallback response when Kaggle vLLM is not connected — keeps the platform
        # answering (graceful degradation) instead of returning 5xx.
        answer = (
            f"[local-fallback] Query received: '{req.query}'. "
            f"Retrieved {len(context)} context document(s) from the vector store. "
            "Connect the Kaggle vLLM tunnel (set VLLM_URL) to get a full LLM answer."
        )
        model = "local-fallback-stub"
    else:
        answer, model = llm

    latency = (time.time() - start) * 1000
    return {
        "answer": answer,
        "latency_ms": round(latency, 2),
        "model": model,
        "context_count": len(context),
    }


@app.get("/health")
def health():
    return {"status": "ok"}
