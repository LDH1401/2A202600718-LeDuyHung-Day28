# Screenshots cần chụp để nộp bài

Stack đang chạy sẵn (xem [../RESULTS.md](../RESULTS.md) để đối chiếu). Mở các URL sau
và chụp màn hình, đặt tên đúng như trong [../SUBMISSION.md](../SUBMISSION.md):

| File cần lưu | URL / lệnh | Ghi chú |
|---|---|---|
| `prefect_ui.png` | http://localhost:4200 → Deployments → `kafka-to-delta` | Cho thấy flow run **COMPLETED** |
| `api_gateway.png` | `curl http://localhost:8080/health` và `/api/v1/chat` | Terminal hoặc http://localhost:8080/docs |
| `grafana_dashboard.png` | http://localhost:3000 (admin/admin) | Tạo panel từ datasource Prometheus, query `rate(http_requests_total[1m])` |
| `smoke_tests_results.png` | `API_BASE_URL=http://localhost:8080 .venv/bin/python -m pytest smoke-tests/ -v` | 8/8 PASSED |
| `production_readiness.png` | `API_BASE_URL=http://localhost:8080 .venv/bin/python scripts/production_readiness_check.py` | 100% READY |

> Lưu ý cổng: máy này dùng `API_PORT=8080` cho gateway (cổng 8000 đã bận). Trên máy chấm
> bài mặc định là `8000`.

## Thêm Grafana datasource + panel nhanh
1. http://localhost:3000 → Connections → Data sources → Add → Prometheus
2. URL: `http://prometheus:9090` → Save & test
3. Dashboards → New → Add visualization → query `http_requests_total{job="api-gateway"}`
