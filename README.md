# Frankfurter FX Analytics Service

A lightweight FastAPI-based microservice for fetching and analyzing EUR→USD exchange rates using the [Frankfurter API](https://www.frankfurter.app/).

## Features

- Fetch EUR→USD exchange rates over a date range
- Calculate statistics: start rate, end rate, mean rate, total % change
- Optional daily breakdown with percentage changes
- Automatic retry logic with exponential backoff
- Local fallback data when API is unavailable
- Health check endpoint for monitoring
- Dockerized deployment

## Quick Start

### Local Development

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the server:**
```bash
uvicorn src.main:app --reload
```

4. **Access the API:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Docker Deployment

1. **Build image:**
```bash
docker build -t fx-analytics .
```

2. **Run container:**
```bash
docker run -p 8000:8000 fx-analytics
```

## API Endpoints

### Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "ok"
}
```

### Summary
```
GET /summary?start=2025-07-01&end=2025-07-03&breakdown=daily
```

**Parameters:**
- `start` (required): Start date in YYYY-MM-DD format
- `end` (required): End date in YYYY-MM-DD format
- `breakdown` (optional): Set to "daily" for daily breakdown, defaults to "none"

**Response:**
```json
{
  "start_date": "2025-07-01",
  "end_date": "2025-07-03",
  "start_rate": 1.08,
  "end_rate": 1.10,
  "mean_rate": 1.09,
  "total_pct_change": 1.85,
  "breakdown": [
    {"date": "2025-07-01", "rate": 1.08, "pct_change": null},
    {"date": "2025-07-02", "rate": 1.09, "pct_change": 0.93},
    {"date": "2025-07-03", "rate": 1.10, "pct_change": 0.91}
  ]
}
```

## Testing

Run tests with pytest:
```bash
pytest tests/ -v
```

## Project Structure

```
.
├── src/
│   ├── main.py              # FastAPI application
│   ├── routes/
│   │   ├── health.py        # Health check endpoint
│   │   └── summary.py       # Summary endpoint
│   ├── services/
│   │   ├── fx_service.py    # API client with retry logic
│   │   └── cache_service.py # Fallback data loader
│   ├── utils/
│   │   └── calculations.py  # Rate calculations
│   └── data/
│       └── sample_fx.json   # Fallback data
├── tests/
│   └── test_summary.py      # Unit and integration tests
├── requirements.txt
├── Dockerfile
└── README.md
```

## Error Handling

- **Invalid date format:** Returns 422 Unprocessable Entity
- **Start date after end date:** Returns 400 Bad Request
- **API unavailable:** Automatically retries 3x with exponential backoff, then uses fallback data
- **No data available:** Returns 204 No Content

## Security

- HTTPS-only requests to external API
- Read-only operations
- Non-root user in Docker container
- Request timeouts (5 seconds)
- No authentication required (public API)

## License

MIT
