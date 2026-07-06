# Lab #28 — Kết quả chạy thực tế (evidence)

Sinh tự động ngày: 2026-07-06 12:28:43 +07

## docker compose ps
```
NAME                     STATUS          PORTS
lab28-api-gateway-1      Up 23 minutes   0.0.0.0:8080->8000/tcp, [::]:8080->8000/tcp
lab28-grafana-1          Up 36 minutes   0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp
lab28-kafka-1            Up 36 minutes   0.0.0.0:9092->9092/tcp, [::]:9092->9092/tcp
lab28-prefect-orion-1    Up 36 minutes   0.0.0.0:4200->4200/tcp, [::]:4200->4200/tcp
lab28-prefect-worker-1   Up 4 minutes    
lab28-prometheus-1       Up 36 minutes   0.0.0.0:9090->9090/tcp, [::]:9090->9090/tcp
lab28-qdrant-1           Up 36 minutes   0.0.0.0:6333->6333/tcp, [::]:6333->6333/tcp, 6334/tcp
lab28-redis-1            Up 36 minutes   0.0.0.0:6379->6379/tcp, [::]:6379->6379/tcp
lab28-zookeeper-1        Up 36 minutes   2888/tcp, 0.0.0.0:2181->2181/tcp, [::]:2181->2181/tcp, 3888/tcp
```

## Smoke tests (pytest smoke-tests/ -v)
```
platform linux -- Python 3.12.3, pytest-9.1.1, pluggy-1.6.0 -- /media/le-duy-hung/code/lab28/Day28-Lab-Assignment/.venv/bin/python
cachedir: .pytest_cache
rootdir: /media/le-duy-hung/code/lab28/Day28-Lab-Assignment
plugins: anyio-4.14.1
collecting ... collected 8 items

smoke-tests/test_e2e.py::TestHappyPath::test_full_inference_returns_200 PASSED [ 12%]
smoke-tests/test_e2e.py::TestHappyPath::test_health_check_passes PASSED  [ 25%]
smoke-tests/test_e2e.py::TestDataIngestion::test_kafka_ingest_and_qdrant_store PASSED [ 37%]
smoke-tests/test_e2e.py::TestObservability::test_prometheus_scrapes_api_gateway PASSED [ 50%]
smoke-tests/test_e2e.py::TestObservability::test_grafana_dashboard_accessible PASSED [ 62%]
smoke-tests/test_e2e.py::TestFailurePath::test_invalid_request_returns_422 PASSED [ 75%]
smoke-tests/test_e2e.py::TestFailurePath::test_timeout_handled_gracefully PASSED [ 87%]
smoke-tests/test_e2e.py::TestFeatureStore::test_feast_redis_has_features PASSED [100%]

============================== 8 passed in 10.78s ==============================
```

## Production readiness (scripts/production_readiness_check.py)
```

=== RELIABILITY ===
  [PASS] Health check endpoint
  [PASS] API Gateway responds

=== OBSERVABILITY ===
  [PASS] Prometheus up
  [PASS] Grafana up
  [PASS] Metrics endpoint exposed

=== SECURITY ===
  [PASS] Unauthorized request rejected

=== VECTOR STORE ===
  [PASS] Qdrant healthy
  [PASS] Collection exists

=== FEATURE STORE ===
  [PASS] Redis reachable

=== KAFKA ===
  [PASS] Kafka topics exist

========================================
Production Readiness Score: 10/10 = 100%
Target: >80% — Status: READY
```

## Observability (scripts/09_verify_observability.py)
```
Integration 9 OK: Prometheus scraping api-gateway (up=1)
Integration 10 SKIP: LANGCHAIN_API_KEY not set (LangSmith optional)
```

## API Gateway /api/v1/chat (local fallback)
```
{"answer":"[local-fallback] Query received: 'What is platform engineering?'. Retrieved 0 context document(s) from the vector store. Connect the Kaggle vLLM tunnel (set VLLM_URL) to get a full LLM answer.","latency_ms":19.85,"model":"local-fallback-stub","context_count":0}
```

## Prefect deployments & completed flow runs
```
deployments: ['kafka-to-delta']
COMPLETED flow runs: 2
```
