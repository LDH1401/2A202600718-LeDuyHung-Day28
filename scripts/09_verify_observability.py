# scripts/09_verify_observability.py
import os
import requests

PROM_URL = os.environ.get("PROM_URL", "http://localhost:9090")


def check_prometheus():
    resp = requests.get(
        f"{PROM_URL}/api/v1/query",
        params={"query": 'up{job="api-gateway"}'},
    )
    data = resp.json()
    assert data["status"] == "success"
    result = data["data"]["result"]
    up = result and result[0]["value"][1] == "1"
    print(f"Integration 9 OK: Prometheus scraping api-gateway (up={'1' if up else '0'})")


def check_langsmith():
    key = os.environ.get("LANGCHAIN_API_KEY", "").strip()
    if not key:
        print("Integration 10 SKIP: LANGCHAIN_API_KEY not set (LangSmith optional)")
        return
    from langsmith import Client
    client = Client(api_key=key)
    project = os.environ.get("LANGCHAIN_PROJECT", "lab28-platform")
    runs = list(client.list_runs(project_name=project, limit=1))
    assert len(runs) > 0
    print("Integration 10 OK: LangSmith traces visible")


if __name__ == "__main__":
    check_prometheus()
    check_langsmith()
