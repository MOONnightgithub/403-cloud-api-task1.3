# 403 Cloud API: Week 1 / Task 1.3

Basic cloud server with a test API endpoint for **403: AI-Based Context-Aware Access Control System**.

## Overview

This is a minimal FastAPI service used to prove end-to-end connectivity between the client app and a
cloud-hosted backend. It is a **Week 1 connectivity skeleton**, not the final AI backend. It does **not**
perform face recognition, voice verification, relationship scoring, or any access decision, and it stores
no data.

## Architecture

```
Client app ──HTTPS/JSON──▶ Render web service (uvicorn + FastAPI) ──▶ JSON response
                                   │
                                   └── GET /health  ◀── Render health check
```

| Item | Choice |
|---|---|
| Framework | FastAPI (Pydantic request validation) |
| Server | uvicorn, binds `0.0.0.0` on the platform-supplied `$PORT` |
| Hosting | Render web service defined by `render.yaml` (Blueprint) |
| State | None (stateless, no database) |

```
app/main.py        FastAPI application
tests/test_api.py  pytest suite
render.yaml        Render Blueprint
Dockerfile         Optional container build (not used by render.yaml)
```

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Service status |
| GET | `/health` | Health check (used by Render) |
| POST | `/api/v1/test` | Validates a JSON body and echoes it back |
| GET | `/docs` | Interactive Swagger UI |

### `GET /`
```json
{"project": "403", "status": "running", "docs": "/docs", "health": "/health"}
```

### `GET /health`
```json
{"status": "ok", "service": "403-cloud-api", "timestamp_utc": "2026-11-23T16:00:00.000000+00:00"}
```

### `POST /api/v1/test`

Request body:

| Field | Type | Rules |
|---|---|---|
| `message` | string | optional, 1–200 chars after trimming, default `"Hello from 403"` |
| `client_id` | string or null | optional, max 100 chars |

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/test" \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello 403","client_id":"week1-demo"}'
```

Response `200`:
```json
{
  "success": true,
  "project": "403",
  "received_message": "Hello 403",
  "message": "Server received: Hello 403",
  "received_client_id": "week1-demo",
  "request_id": "0b1f6c1e-6a52-4c5e-9d57-6d3f1c1f9a77",
  "server_time_utc": "2026-11-23T16:00:00.000000+00:00"
}
```

Invalid input (empty or too-long message, wrong type, malformed JSON) returns `422` with FastAPI's
validation error details.

## Local installation

Requires Python 3.10+ (3.12 recommended, matching deployment).

```bash
python -m venv .venv
```
Windows PowerShell: `.venv\Scripts\Activate.ps1`
macOS/Linux: `source .venv/bin/activate`

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

The suite covers all three endpoints, the response fields (UUID request ID, UTC timestamp), defaults, and
invalid input handling (422), plus 404 and 405 cases.

## Cloud deployment (Render)

1. Push this folder to a GitHub repository, with `render.yaml` at the repository root.
2. In Render choose **New + → Blueprint** and connect the repository.
3. Review the plan Render shows (`render.yaml` requests the **free** plan) and apply.
4. Wait for the build and deploy to finish. Render assigns the public URL.
5. Verify, replacing `YOUR-RENDER-URL` with the real URL:
   ```bash
   curl https://YOUR-RENDER-URL/health
   curl -X POST https://YOUR-RENDER-URL/api/v1/test -H "Content-Type: application/json" -d '{"message":"Hello 403"}'
   ```

Deployment settings (see `render.yaml`):

- **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Render injects `$PORT`.
- **Health check:** `GET /health` must return 200.
- **Python version:** pinned through the `PYTHON_VERSION` environment variable.
- **Free plan note:** free services spin down when idle, so the first request after a pause can take about a minute.

## Security and scope

- Do not send real biometric samples, message contents, passwords, or personal data to this test API.
- CORS is open (`*`) for development only. Restrict allowed origins before production.
- Add HTTPS-only enforcement, authentication, and rate limiting before handling project data.
- The proposal mentions an iOS client while the Week 1 task list says Android. Confirm the client platform with
  the team; this API is platform-independent.
