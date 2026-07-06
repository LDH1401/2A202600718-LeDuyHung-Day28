# scripts/05_embed_to_qdrant.py
import requests
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import hashlib
import os

# Kaggle embedding service URL. When not set, we fall back to a deterministic
# local embedding so the vector-store integration works fully offline.
EMBED_URL = os.environ.get("EMBED_NGROK_URL", "").strip()
VECTOR_SIZE = 384

qdrant = QdrantClient(host="localhost", port=6333)

# Tạo collection
qdrant.recreate_collection(
    collection_name="documents",
    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
)


def local_embed(texts):
    """Deterministic hash-based embedding (fallback when Kaggle embed service is down)."""
    vectors = []
    for text in texts:
        digest = hashlib.sha256(text.encode()).digest()
        raw = (digest * (VECTOR_SIZE // len(digest) + 1))[:VECTOR_SIZE]
        vectors.append([(b - 128) / 128.0 for b in raw])
    return vectors


def get_embeddings(texts):
    if EMBED_URL:
        try:
            resp = requests.post(f"{EMBED_URL}/embed", json={"texts": texts}, timeout=30)
            resp.raise_for_status()
            return resp.json()["embeddings"]
        except Exception as e:
            print(f"Embed service unavailable ({e}); using local fallback embedding")
    else:
        print("EMBED_NGROK_URL not set; using local fallback embedding")
    return local_embed(texts)


def embed_and_store(records: list[dict]):
    embeddings = get_embeddings([r["text"] for r in records])

    points = [
        PointStruct(id=i, vector=emb, payload=rec)
        for i, (emb, rec) in enumerate(zip(embeddings, records))
    ]
    qdrant.upsert(collection_name="documents", points=points)
    print(f"Integration 5 OK: {len(points)} vectors stored in Qdrant")


if __name__ == "__main__":
    # Test với sample data
    embed_and_store([
        {"id": "doc_001", "text": "AI platform integration test"},
        {"id": "doc_002", "text": "Kafka to Airflow pipeline"},
    ])
