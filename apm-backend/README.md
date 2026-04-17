# APM Backend (API Performance Monitor)

A robust backend for monitoring API performance, capturing event logs, and providing real-time analytics for your applications. Built with **FastAPI**, **MongoDB**, and **Redis**.

## 🚀 Features
- **Project Management**: Create and manage multiple projects with unique API keys.
- **Event Ingestion**: High-performance event ingestion via Redis Streams.
- **Real-time Updates**: WebSockets (via Redis Pub/Sub) for live dashboard updates.
- **Smart Alerting System**: Automated monitoring for Error Rates and Latency with Slack integration and anti-spam cooldowns.
- **Analytics & Metrics**: Comprehensive metrics including Latency (Avg, P95, P99), Error Rates, and Endpoint stats.
- **Authentication**: Secure JWT-based auth with Refresh Token rotation.

## 🛠️ Tech Stack
- **Framework**: FastAPI
- **Database**: MongoDB (Motor)
- **Caching/Queue**: Redis
- **Alerting**: Slack Webhooks & `httpx`

---

## 📡 API Reference

### 🔐 Authentication (`/api/v1/auth`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/register` | Register a new user account. |
| `POST` | `/login` | Authenticate and receive Access & Refresh tokens. |
| `POST` | `/refresh` | Get new tokens using a valid Refresh Token. |
| `POST` | `/logout` | Invalidate current session and tokens. |

### 📁 Projects (`/api/v1/projects`)
*All endpoints require Bearer Token Authentication*
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | List all projects owned by the user. |
| `POST` | `/` | Create a new project (optionally with Slack Webhook). |
| `GET` | `/{project_id}` | Fetch detailed project information. |
| `PATCH` | `/{project_id}` | Update project name or Slack configuration. |
| `DELETE` | `/{project_id}` | Permanently delete a project and its data. |
| `POST` | `/{project_id}/rotate-key` | Generate a new SDK API key and invalidate the old one. |

### 📥 SDK Ingestion (`/api/v1/sdk`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/ingest` | Ingest API events. Requires `x-api-key` header. |

### 📊 Metrics & Analytics
*All endpoints require Bearer Token Authentication*
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/projects/{id}/metrics/overall` | Summary metrics (Total, Error Rate, Latency). |
| `GET` | `/api/v1/projects/{id}/metrics/timeseries` | Data points for graph visualizations. |
| `GET` | `/api/v1/projects/{id}/metrics/endpoints` | Top endpoints by performance and error rate. |
| `GET` | `/api/v1/projects/{id}/events` | List detailed event logs for a project. |

### 🔔 Smart Alerting (`/api/v1/projects/{id}/alerts`)
*All endpoints require Bearer Token Authentication*
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/` | Create a new alert (error_rate or latency). |
| `GET` | `/` | List all alerts configured for the project. |
| `PATCH` | `/{alert_id}` | Enable/Disable or update alert thresholds. |
| `DELETE` | `/{alert_id}` | Delete an alert configuration. |

### ⚡ Real-Time (WebSockets)
| Protocol | Endpoint | Description |
| :--- | :--- | :--- |
| `WS` | `/api/v1/ws/projects/{id}?token={JWT}` | Live stream of new events and 10s metrics updates. |

---

## 🏗️ Architecture & Workers
1.  **Main API**: Handles HTTP requests and WebSocket connections.
2.  **Event Processor (`app/workers/event_processor.py`)**: Consumes events from Redis Stream and persists them to MongoDB.
3.  **Alert Worker (`app/workers/alert_worker.py`)**: Periodic evaluation of alerts (every 30s) and Slack notifications with a 2-minute cooldown.

## 📦 Local Setup
1. `pip install -r requirements.txt`
2. Configure `.env` (MongoDB, Redis, JWT_SECRET).
3. Start API: `uvicorn app.main:app --reload`
4. Start Workers:
   - `python -m app.workers.event_processor`
   - `python -m app.workers.alert_worker`
