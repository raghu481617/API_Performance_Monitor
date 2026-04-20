import asyncio
import logging
import json
import os
import sys
from datetime import datetime, timedelta
from bson import ObjectId

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app.redis_client import init_redis, get_redis_client
from app.database import init_db
from app.config import get_collection
from app.helpers.alert_helper import (
    calculate_error_rate, 
    calculate_avg_latency,
    should_trigger_alert,
    calculate_rolling_avg
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("alert_worker")

def get_window_delta(window_str: str) -> timedelta:
    mapping = {
        "1m": timedelta(minutes=1),
        "5m": timedelta(minutes=5),
        "15m": timedelta(minutes=15),
        "1h": timedelta(hours=1)
    }
    return mapping.get(window_str, timedelta(minutes=5))

async def trigger_slack_alert(webhook_url: str, message: str):
    """
    Sends a notification to Slack using a webhook URL.
    """
    import httpx
    try:
        async with httpx.AsyncClient() as client:
            payload = {"text": message}
            response = await client.post(webhook_url, json=payload, timeout=10.0)
            if response.status_code == 200:
                logger.info(f"Slack alert sent successfully.")
            else:
                logger.error(f"Slack API returned {response.status_code}: {response.text}")
    except Exception as e:
        logger.error(f"Failed to send Slack alert: {e}")

async def evaluate_alerts():
    """
    Main loop for alert evaluation. Runs every 30 seconds.
    Upgraded with Cooldown and Dedup (Phase 5.5).
    """
    logger.info("Starting Smart Alert Worker...")
    
    await init_db()
    await init_redis()
    
    redis = await get_redis_client()
    alerts_coll = get_collection("APMAlerts")
    projects_coll = get_collection("APMProjects")
    events_coll = get_collection("APMEvents")
    
    # Configurable cooldown (2 minutes)
    COOLDOWN_SEC = 120 
    
    while True:
        try:
            # 1. Fetch enabled alerts
            cursor = alerts_coll.find({"enabled": True})
            async for alert in cursor:
                project_id = alert["project_id"]
                alert_id = str(alert["_id"])
                alert_type = alert["type"]
                threshold = alert["threshold"]
                window = alert["window"]
                
                # 2. SMART CHECK: Cooldown & Deduplication
                if redis and not await should_trigger_alert(redis, alert_id, COOLDOWN_SEC):
                    continue
                
                # 3. Get project info (for slack webhook and name)
                project = await projects_coll.find_one({"_id": ObjectId(project_id)})
                if not project or not project.get("slack_webhook_url"):
                    continue
                
                slack_url = project["slack_webhook_url"]
                
                # 4. Fetch events within timeline
                lookback = get_window_delta(window)
                start_time = datetime.utcnow() - lookback
                
                events_cursor = events_coll.find({
                    "project_id": project_id,
                    "timestamp": {"$gte": start_time}
                })
                events = await events_cursor.to_list(length=2000)
                
                if not events:
                    continue
                
                # 5. Evaluate Threshold
                triggered = False
                msg_body = ""
                
                if alert_type == "error_rate":
                    error_rate = calculate_error_rate(events)
                    if error_rate > threshold:
                        triggered = True
                        msg_body = f"🚨 *SMART ALERT: High Error Rate*\nProject: `{project['name']}`\nThreshold: {threshold * 100}%\nCurrent: {round(error_rate * 100, 2)}%\nWindow: {window}"
                
                elif alert_type == "latency":
                    avg_latency = calculate_avg_latency(events)
                    if avg_latency > threshold:
                        triggered = True
                        msg_body = f"🚨 *SMART ALERT: High Latency*\nProject: `{project['name']}`\nThreshold: {threshold} ms\nCurrent: {round(avg_latency, 2)} ms\nWindow: {window}"
                
                elif alert_type == "anomaly":
                    # Basic anomaly: Current > Historical Avg * Multiplier
                    current_avg = calculate_avg_latency(events)
                    historical_avg = await calculate_rolling_avg(project_id, "latency", 60)
                    
                    if historical_avg > 0 and current_avg > historical_avg * threshold:
                        triggered = True
                        msg_body = f"🧠 *INTELLIGENT ALERT: Anomaly Detected*\nProject: `{project['name']}`\nReason: Latency is {round(current_avg/historical_avg, 1)}x higher than 1h average.\nBaseline: {round(historical_avg, 1)}ms\nCurrent: {round(current_avg, 1)}ms"
                
                # 6. Push to Slack & Broadcast for Live Updates
                if triggered:
                    await trigger_slack_alert(slack_url, msg_body)
                    
                    # Real-time WebSocket Broadcast
                    from app.logic.ws_logic import broadcast
                    await broadcast(project_id, {
                        "type": "alert_triggered",
                        "data": {
                            "alert_id": alert_id,
                            "title": f"High {alert_type.replace('_', ' ').title()}",
                            "message": msg_body.split('\n')[0],
                            "project_name": project['name']
                        }
                    })

                    # Update Redis state with TTL (Cooldown)
                    await redis.setex(f"alert:last_triggered:{alert_id}", COOLDOWN_SEC, str(datetime.utcnow()))
                    logger.info(f"Alert triggered and broadcasted for AlertID: {alert_id}")
                    
        except Exception as e:
            logger.error(f"Worker Loop iteration error: {e}")
            
        await asyncio.sleep(20) # Slightly faster loop than sleep interval to catch windows

if __name__ == "__main__":
    try:
        asyncio.run(evaluate_alerts())
    except KeyboardInterrupt:
        logger.info("Alert Worker shutdown")
