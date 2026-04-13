# APM Backend (API Performance Monitor)

A robust backend for monitoring API performance, capturing event logs, and providing real-time analytics for your applications. Built with **FastAPI**, **MongoDB**, and **Redis**.

## 🚀 Features
- **Project Management**: Create and manage multiple projects with unique API keys.
- **Event Ingestion**: High-performance event ingestion via Redis Streams.
- **Real-time Updates**: WebSockets (via Redis Pub/Sub) for live dashboard updates.
- **Analytics & Metrics**: Comprehensive metrics including Latency (Avg, P95, P99), Error Rates, and Endpoint stats.
- **Authentication**: Secure JWT-based auth with Refresh Token rotation and Logout functionality.
- **Background Processing**: Dedicated worker for processing event streams and data persistence.

## 🛠️ Tech Stack
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: [MongoDB](https://www.mongodb.com/) (Motor driver)
- **Caching/Queue**: [Redis](https://redis.io/)
- **Containerization**: [Docker](https://www.docker.com/) & [Docker Compose](https://docs.docker.com/compose/)
- **Analytics**: NumPy for percentile calculations

## 📦 Getting Started

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (Recommended)
- MongoDB & Redis (if running locally)

### Local Setup
1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd apm-backend
   ```

2. **Setup virtual environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   Create a `.env` file based on the provided settings:
   ```env
   MONGODB_URL=your_mongodb_url
   MONGODB_DB_NAME=apm_db
   REDIS_URL=redis://localhost:6379
   JWT_SECRET=your_super_secret_key
   ```

4. **Run with Docker (Recommended)**:
   ```bash
   docker-compose up --build
   ```

5. **Run Manually**:
   Start the Main API:
   ```bash
   uvicorn app.main:app --reload
   ```
   Start the Event Processor Worker:
   ```bash
   python -m app.workers.event_processor
   ```

## 📚 API Documentation
Once the server is running, you can access:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🏗️ Architecture
The project follows a **Router-Logic-Helper** architecture:
- `app/routers`: API endpoint definitions and middleware integration.
- `app/logic`: Core business logic and database interactions.
- `app/helpers`: Utility functions and authentication helpers.
- `app/models`: Pydantic and Database models.
- `app/workers`: Background stream processing.
