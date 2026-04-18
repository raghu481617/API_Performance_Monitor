# 🚀 APM Backend (Advanced Performance Monitor)

A high-performance, enterprise-grade Application Performance Monitoring (APM) backend built for real-time observability. Leveraging **FastAPI**, **MongoDB**, **Redis Streams**, and **WebSockets** to provide millisecond-latency insights into your API ecosystem.

---

## 💎 Premium Features

### 🛡️ High-Speed SDK Ingestion (O(1) Auth)
*   **Performance First**: Authenticates SDK requests in `<1ms` using a dual-hash strategy (SHA256 for O(1) indexed lookups + Bcrypt for legacy safety).
*   **Atomic Rate Limiting**: Sliding window rate limiter via Redis Sorted Sets to prevent API abuse.
*   **Redis Streams**: Decouples ingestion from processing to handle massive traffic spikes without dropping packets.

### 📊 Real-Time Observability
*   **Eager Pre-aggregation**: Background workers classify events into latency buckets (`fast`, `moderate`, `slow`) and update atomic Redis counters instantly.
*   **Pub/Sub WebSocket Mesh**: Real-time event broadcasting and 10s metrics updates synchronized across multiple server instances via Redis Pub/Sub.
*   **Analytical Power**: Deep-dive metrics including **P50, P95, and P99** latencies using MongoDB Aggregation Pipelines.

### 🔔 Smart Alerting Engine
*   **Threshold Monitoring**: Automated checks for Error Rates and Average Latency.
*   **Anti-Spam Logic**: Distributed cooldown and deduplication using Redis to prevent "Alert Fatigue."
*   **Slack Integration**: Instant notifications with rich markdown formatting.

### 🧹 Auto-Pilot Maintenance
*   **90-Day Data Retention**: Automatic cleanup of historical event data via MongoDB TTL (Time-To-Live) indexes.
*   **Cascade Purge**: Deleting a project automatically cleans up all associated events, alerts, and cached statistics.

---

## 🏗️ System Architecture

```mermaid
graph TD
    SDK[SDK / Client] -->|HTTP POST| API[FastAPI Gateway]
    API -->|Rate Limit| RedisRL[Redis Rate Limiter]
    API -->|Push| RStream[Redis Streams]
    
    RStream -->|Consume| Worker[Event Processor Worker]
    Worker -->|Write| Mongo[(MongoDB)]
    Worker -->|Update| RStats[Redis Stats/Counters]
    Worker -->|Broadcast| WSS[WebSocket Service]
    
    WSS -->|Live Update| Dashboard[Real-time Dashboard]
    
    AlertWorker[Alert Engine Worker] -->|Poll| Mongo
    AlertWorker -->|Check| RCooldown[Redis Cooldown Cache]
    AlertWorker -->|Notify| Slack[Slack Webhook]
```

---

## 🛠️ Tech Stack
*   **FastAPI**: Modern, high-performance Python web framework.
*   **MongoDB (Motor)**: Document database for high-volume event storage.
*   **Redis**: Multi-purpose layer for Streams (Queue), Pub/Sub (Messaging), and Caching (Stats).
*   **Pydantic v2**: Strict data validation and serialization.
*   **Docker & Docker Compose**: Seamless containerized deployment.

---

## 🚀 Getting Started

### 🐳 Quick Start with Docker
The easiest way to get the entire stack (API, Workers, Mongo, Redis) running is using Docker Compose:

```bash
# 1. Clone the repository
git clone <repo-url>
cd apm-backend

# 2. Build and Start
docker-compose up --build
```
*   **API**: `http://localhost:8000`
*   **Interactive Docs**: `http://localhost:8000/docs`

### 🐍 Local Manual Setup
If you prefer running outside Docker:

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Environment Config**: Create a `.env` file:
    ```env
    MONGO_URI=mongodb://localhost:27017
    REDIS_URL=redis://localhost:6379
    JWT_SECRET=your_super_secret_key
    ```
3.  **Start Components**:
    ```bash
    # Terminal 1: API & WS
    uvicorn app.main:app --reload

    # Terminal 2: Event Processor
    python -m app.workers.event_processor

    # Terminal 3: Alert Engine
    python -m app.workers.alert_worker
    ```

---

## 📡 API Overview

## 📡 Detailed API Reference

### 🔐 Authentication (`/api/v1/auth`)
| Method | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `POST` | `/register` | User Registration | Creates a new admin account with hashed password storage. |
| `POST` | `/login` | User Login | Validates credentials and returns a short-lived **Access Token** and a long-lived **Refresh Token**. |
| `POST` | `/refresh` | Token Rotation | Uses a Refresh Token to generate a new pair of tokens (implements security rotation). |
| `POST` | `/logout` | Logout | Revokes the Refresh Token in the database to end the session securely. |

### 📁 Project Management (`/api/v1/projects`)
*Requires Bearer Token*
| Method | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | List Projects | Returns all projects owned by the authenticated user. |
| `POST` | `/` | Create Project | Initializes a new project and generates the initial **O(1) SDK API Key**. |
| `GET` | `/{id}` | Project Details | Fetches metadata for a specific project. |
| `PATCH` | `/{id}` | Update Project | Allows changing the project name or updating the Slack Webhook URL. |
| `DELETE` | `/{id}` | Cascade Delete | Deletes the project and **permanently purges** all associated events, alerts, and stats. |
| `POST` | `/{id}/rotate-key`| Rotate API Key | Generates a new SDK key and invalidates the old one instantly. |

### 📥 SDK Ingestion (`/api/v1/sdk`)
*Requires `X-API-Key` Header*
| Method | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Key Validation | Checks if the provided API Key is valid and the project is active. |
| `POST` | `/events` | Single Ingest | Accepts one event and pushes it to the high-speed Redis Stream. Returns `202 Accepted`. |
| `POST` | `/batch` | Batch Ingest | Accepts up to **100 events** in one request for high-throughput efficiency. |

### 📊 Metrics & Logs (`/api/v1/projects/{id}`)
*Requires Bearer Token*
| Method | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `GET` | `/metrics` | Core Stats | Returns Total Requests, Error Rate, Avg Latency, and **P50/P95/P99** percentiles. |
| `GET` | `/timeseries` | Graph Data | Aggregates data into time-buckets (1m, 5m, 1h) for chart plotting. |
| `GET` | `/endpoints` | Endpoint Stats | Lists the top-performing and most-failing endpoints in your application. |
| `GET` | `/status-codes`| Distribution | Provides a breakdown of HTTP status codes (2xx, 3xx, 4xx, 5xx). |
| `GET` | `/events` | Event Logs | Paginated list of raw event logs with filters for status, endpoint, and date. |

### 🔔 Alert Configuration (`/api/v1/projects/{id}/alerts`)
*Requires Bearer Token*
| Method | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `POST` | `/` | Create Alert | Sets up a new rule (e.g., "Alert me if error rate > 5% over 5 mins"). |
| `GET` | `/` | List Alerts | Returns all configured alert rules for the project. |
| `PATCH` | `/{alert_id}` | Update Alert | Enables/disables an alert or modifies its threshold/window. |
| `DELETE` | `/{alert_id}` | Delete Alert | Removes the alert rule. |

### ⚡ Real-Time Streaming
| Protocol | Endpoint | Description | What it does |
| :--- | :--- | :--- | :--- |
| `WS` | `/api/v1/ws/projects/{id}?token={JWT}` | Live Stream | Pushes **new events** as they happen and **metrics updates** every 10 seconds. |

---

## 📈 Scalability Note
This backend is designed for horizontal scaling. Multiple API instances can be deployed behind a Load Balancer; they will communicate via **Redis Pub/Sub** to ensure WebSockets receive updates regardless of which instance processed the event.

---
Developed with ❤️ by the APM Team.
