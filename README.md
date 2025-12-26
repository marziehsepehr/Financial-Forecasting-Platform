```markdown
# Financial Forecasting Platform

Production-ready machine learning platform for stock price prediction using real data, modern time-series forecasting, and full observability stack.

Real Yahoo Finance data + Facebook Prophet + Technical Indicators + Docker Compose + VictoriaMetrics + Grafana + Loki + Tempo

## Features

### Observability Stack (Production-Ready)
- VictoriaMetrics — High-performance time-series database
- Grafana — Dashboards and alerting
- Loki — Log aggregation
- Tempo — Distributed tracing
- vmagent — Metrics collection
- Promtail — Log shipping agent

### Machine Learning
- Real stock data from Yahoo Finance (yfinance)
- Facebook Prophet time-series forecasting model
- Technical indicators via ta library: RSI, SMA, EMA, Bollinger Bands, etc.
- Confidence intervals and seasonality detection
- Structured logging, custom metrics and traces

### API Endpoints
- POST /api/v1/predict/price — Get stock price prediction
- GET /health — Health check
- GET /metrics — Prometheus compatible metrics
- GET /docs — Interactive Swagger UI

## Quick Start (≈ 5 minutes)

### 1. Extract & Enter Directory
```bash

cd financial-forecasting-platform
```

### 2. Build
```bash
docker compose build
```

### 3. Run (detached mode)
```bash
docker compose up -d
```

### 4. Test — Real Apple (AAPL) Prediction
```bash
curl -X POST http://localhost:8000/api/v1/predict/price \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "days_ahead": 1}'
```

Example Response:
```json
{
  "symbol": "AAPL",
  "current_price": 178.50,
  "predicted_price": 180.25,
  "confidence_interval": {
    "lower": 175.20,
    "upper": 185.30
  },
  "confidence_score": 0.85,
  "prediction_date": "2025-01-02",
  "model_used": "prophet_v1",
  "features_used": ["historical_prices", "time", "seasonality"]
}
```

## Available Services

| Service             | URL                            | Credentials      |
|---------------------|--------------------------------|------------------|
| API                 | http://localhost:8000          | —                |
| Swagger UI          | http://localhost:8000/docs     | —                |
| Prometheus Metrics  | http://localhost:8000/metrics  | —                |
| VictoriaMetrics     | http://localhost:8428          | —                |
| Grafana             | http://localhost:3000          | admin / admin    |
| Loki (Logs)         | http://localhost:3100          | —                |
| Tempo (Tracing)     | http://localhost:3200          | —                |

## Real-World Examples

### Predict Tesla (TSLA) — 3 days ahead
```bash
curl -X POST http://localhost:8000/api/v1/predict/price \
  -H "Content-Type: application/json" \
  -d '{"symbol": "TSLA", "days_ahead": 3}'
```

### Check Metrics in VictoriaMetrics
```bash
curl 'http://localhost:8428/api/v1/query?query=model_prediction_count_total'
```

### View Logs in Grafana
1. Open http://localhost:3000 → Login: admin/admin
2. Go to Explore
3. Select Loki
4. Run query: `{container="financial-ml-app"} |= "prediction"`

## Project Structure

```
financial-forecasting-platform/
├── docker-compose.yml       # Complete observability + app stack
├── Dockerfile               # FastAPI application
├── requirements.txt
├── .env                     # Environment variables
│
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py
│   ├── health.py
│   │
│   ├── api/
│   │   └── predictions.py   # Prediction endpoint
│   │
│   ├── data/
│   │   ├── data_service.py  # Yahoo Finance data fetch
│   │   └── feature_engineering.py
│   │
│   ├── models/
│   │   ├── price_predictor.py   # Prophet model
│   │   └── model_registry.py
│   │
│   └── observability/
│       ├── logging.py
│       ├── metrics.py
│       └── tracing.py       # OpenTelemetry
│
└── config/
    ├── prometheus.yml
    ├── tempo.yaml
    ├── promtail-config.yaml
    └── grafana/
        ├── datasources/
        └── dashboards/
```

## Data & Model Flow

```
HTTP Request → FastAPI
      ↓
Fetch real data (Yahoo Finance)
      ↓
Compute technical indicators
      ↓
Train/Forecast with Prophet
      ↓
Return prediction + confidence interval
      ↓
All actions logged, metered & traced → Observability stack
```

## Collected Metrics (PromQL examples)

**Business**
```promql
model_prediction_count_total{model_type="price_predictor", symbol="AAPL"}
prediction_confidence_score{model_type="price_predictor"}
price_prediction_value_usd{symbol="AAPL"}
```

**ML Performance**
```promql
model_inference_duration_seconds{model_type="price_predictor"}
feature_computation_duration_seconds{feature_type="technical"}
model_error_count_total{model_type="price_predictor"}
```

**System**
```promql
http_requests_total{method="POST", endpoint="/api/v1/predict/price"}
data_fetch_duration_seconds{data_source="yahoo_finance", status="success"}
```

## Troubleshooting

| Issue                                | Solution                                                                 |
|--------------------------------------|--------------------------------------------------------------------------|
| No data found for symbol             | Use valid tickers: AAPL, TSLA, GOOGL, MSFT, AMZN, etc.                   |
| Port already in use                  | `docker compose down` then `sudo lsof -i :8000` and kill if necessary   |
| Model prediction failed              | Check logs: `docker compose logs app`<br>Usually needs ≥30 days of data |
| Permission denied (docker)           | Add user to docker group: `sudo usermod -aG docker $USER` then relogin  |

## Next Steps & Improvements

- Test with more symbols and time horizons
- Create custom Grafana dashboards
- Add model backtesting & evaluation metrics
- Implement model caching
- Add authentication to API
- Include more advanced models (LSTM, XGBoost, Transformers)
- Add risk scoring & anomaly detection

```

 