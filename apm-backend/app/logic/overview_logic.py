import logging
from datetime import datetime, timedelta, timezone
from typing import List, Dict
from app.config import get_collection
from app.logic.project_logic import get_projects
from app.logic.metrics_logic import get_metrics, get_timeseries
import numpy as np

logger = logging.getLogger(__name__)

async def get_system_overview(user_id: str):
    # 1. Get all accessible projects
    projects = await get_projects(user_id)
    if not projects:
        return {
            "stats": {
                "total_requests": "0",
                "error_rate": "0.00",
                "avg_latency": "0",
                "active_alerts": "0"
            },
            "timeseries": [],
            "recent_incidents": []
        }

    total_requests = 0
    total_errors = 0
    latencies = []
    
    # 2. Collect metrics for each project (last 24h)
    for project in projects:
        try:
            m = await get_metrics(user_id, project.id, "24h")
            total_requests += m.get("total", 0)
            total_errors += m.get("errors", 0)
            # This is a bit heavy, but for overview we might want to store pre-aggregated stats in Redis
            # For now, let's just use the project-level metrics
            if m.get("avg_ms"):
                latencies.append(m["avg_ms"])
        except Exception as e:
            logger.error(f"Error fetching metrics for project {project.id}: {e}")

    # 3. Get Recent Incidents (Alerts) across all projects
    alerts_coll = get_collection("APMAlerts")
    project_ids = [p.id for p in projects]
    recent_alerts = await alerts_coll.find(
        {"project_id": {"$in": project_ids}, "status": "active"}
    ).sort("created_at", -1).to_list(10)

    formatted_alerts = []
    for a in recent_alerts:
        project_name = next((p.name for p in projects if p.id == a["project_id"]), "Unknown")
        formatted_alerts.append({
            "id": str(a["_id"]),
            "title": a["name"],
            "severity": a["severity"],
            "time": a["created_at"].strftime("%H:%M"),
            "project": project_name
        })

    # 4. Aggregated Timeseries (Optional/Simplified for now)
    # We could fetch timeseries for all and sum them up, but that's O(N_projects)
    # For a real system, we'd have a global aggregate table.
    
    return {
        "stats": {
            "total_requests": f"{total_requests/1000000:.1f}M" if total_requests >= 1000000 else str(total_requests),
            "error_rate": f"{(total_errors / total_requests * 100):.2f}" if total_requests > 0 else "0.00",
            "avg_latency": str(int(np.mean(latencies))) if latencies else "0",
            "active_alerts": str(len(recent_alerts))
        },
        "timeseries": [], # Placeholder for now to avoid heavy computation
        "recent_incidents": formatted_alerts
    }
