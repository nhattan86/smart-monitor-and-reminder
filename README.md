# Smart Monitor & Reminder — v3.0.0

> Real-time IoT monitoring with a dual-presentation layer: **Grafana** (time-series analytics) + **Custom Web UI** (live MQTT terminal + widgets).

## Architecture

```
MQTT Broker (Mosquitto)
       │
       ├─── Ingestion Service ────▶ InfluxDB 3 Core ────▶ Grafana 13.0.1
       │
       └─── Web UI Backend (FastAPI) ────▶ WebSocket ────▶ Custom Web UI
                    │
                    └── Widget Adapters (Weather · Quote · News · GitHub)
```

## Services

| Service | Image / Port | Purpose |
|---------|-------------|---------|
| `mosquitto` | `eclipse-mosquitto:2.0.21` · 1883/9001 | MQTT broker |
| `influxdb` | `influxdb:3-core` · 8181 | Time-series database |
| `ingestion` | `./ingestion` | MQTT → InfluxDB bridge |
| `grafana` | `grafana/grafana:13.0.1` · 3000 | Analytics dashboards |
| `webui-backend` | `./webui/backend` · 8000 | FastAPI + WebSocket API |
| `webui-frontend` | `nginx:1.27-alpine` · 80 | Static UI + nginx proxy |
| `smart-monitor-and-reminder` | `./` | MQTT broadcaster |

## Quick Start

### 1. Environment

```bash
cp .env.example .env
# Edit .env — the GNEWS_API_KEY and INFLUXDB_TOKEN are already set
```

### 2. Start the Stack

```bash
docker compose --env-file .env up -d --build
```

### 3. Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| **Custom Web UI** | http://localhost | — |
| **Grafana** | http://localhost:3000 | admin / admin123 |
| **InfluxDB API** | http://localhost:8181 | Bearer token from `.env` |
| **FastAPI Docs** | http://localhost:8000/api/docs | — |

## Development

### Run Ingestion Tests

```bash
cd ingestion
pip install -r requirements.txt
pytest tests/ -v
```

### Run Web Backend Tests

```bash
cd webui/backend
pip install -r requirements.txt
pytest tests/ -v
```

### MQTT Configuration

When running **outside Docker**: update `mqtt-info.json` to use `127.0.0.1`.
When running **inside Docker**: the stack uses `mqtt-info.docker.json` (mounted as `mqtt-info.json`).

## Configuration Files

| File | Purpose |
|------|---------|
| `config.json` | Content schedule, API endpoints, timing |
| `mqtt-info.json` | Local MQTT credentials (gitignored) |
| `mqtt-info.docker.json` | Docker MQTT config (broker=`mosquitto`) |
| `.env` | All secrets and environment (gitignored) |
| `.env.example` | Template with placeholders |

## Project Structure

```
├── app.py                        # MQTT broadcaster
├── ingestion/                    # MQTT → InfluxDB service
│   ├── domain/                   # Pure domain models + parsers
│   ├── adapters/                 # MQTT + InfluxDB adapters
│   └── tests/                    # Unit tests
├── grafana/
│   └── provisioning/             # Declarative datasource + dashboard
├── webui/
│   ├── backend/                  # FastAPI service
│   │   ├── adapters/             # External API adapters
│   │   ├── services/             # Cache + WS manager + MQTT subscriber
│   │   └── routers/              # FastAPI routers
│   └── frontend/                 # Static HTML/CSS/JS
│       ├── css/                  # main · widgets · animations
│       └── js/                   # app · ws-client · widgets
└── mosquitto/
    └── mosquitto.conf            # Broker configuration
```

## Widget Data Sources

| Widget | Source | Cache TTL |
|--------|--------|-----------|
| Weather | Open-Meteo (HCMC, no key) | 10 min |
| Quote | ZenQuotes.io (no key) | 1 hour |
| VN News | GNews.io (API key in `.env`) | 30 min |
| Global News | GNews.io (API key in `.env`) | 30 min |
| GitHub Trending | github-trending-api.vercel.app | 1 hour |

## Engineering Principles

- **Adapter Pattern** — all third-party integrations behind typed interfaces
- **Custom Exceptions** — never expose httpx/paho errors to callers
- **TDD** — tests written alongside production code (BOC/FIRST)
- **Clean Architecture** — domain models have zero I/O dependencies
- **SOLID** — SRP per service, DIP via protocols, OCP via adapters
