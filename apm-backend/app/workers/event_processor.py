import asyncio
import logging
import json
import os
import sys
from datetime import datetime

# Add the project root to sys.path to allow absolute imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app.redis_client import init_redis, get_redis_client
from app.database import init_db
from app.config import get_collection

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("event_processor")

async def process_events():
    """
    Background worker that reads events from Redis Stream and writes to MongoDB.
    """
    logger.info("Initializing Event Processor Worker...")
    
    # Initialize DB and Redis
    await init_db()
    await init_redis()
    
    redis = await get_redis_client()
    collection = get_collection("APMEvents")
    
    stream_key = "stream:events"
    last_id = "0-0"  # Start from the beginning or use '$' for new items only. 
                     # Using '0-0' for first run to catch any missed events.
    
    logger.info(f"Worker started. Listening to stream: {stream_key}")
    
    while True:
        try:
            # Read from stream
            # block=5000 means wait up to 5 seconds if no data
            streams = await redis.xread({stream_key: last_id}, count=10, block=5000)
            
            if not streams:
                continue
                
            for stream, messages in streams:
                for message_id, data in messages:
                    try:
                        # Convert Redis bytes to proper types
                        event_doc = {
                            "project_id": data[b"project_id"].decode("utf-8"),
                            "method": data[b"method"].decode("utf-8"),
                            "endpoint": data[b"endpoint"].decode("utf-8"),
                            "status_code": int(data[b"status_code"]),
                            "response_time_ms": float(data[b"response_time_ms"]),
                            "error_message": data[b"error_message"].decode("utf-8"),
                            "tags": json.loads(data[b"tags"].decode("utf-8")),
                            "timestamp": datetime.fromisoformat(data[b"timestamp"].decode("utf-8"))
                        }
                        
                        # Insert into MongoDB
                        await collection.insert_one(event_doc)
                        
                        # 3. Broadcast for Live Updates (Phase 4.5)
                        # We publish to Redis so the API process can pick it up via Pub/Sub
                        broadcast_payload = {
                            "project_id": event_doc["project_id"],
                            "payload": {
                                "type": "new_event",
                                "data": {
                                    "id": str(event_doc["_id"]),
                                    "method": event_doc["method"],
                                    "endpoint": event_doc["endpoint"],
                                    "status_code": event_doc["status_code"],
                                    "response_time_ms": event_doc["response_time_ms"],
                                    "timestamp": event_doc["timestamp"].isoformat()
                                }
                            }
                        }
                        await redis.publish("ws:broadcast", json.dumps(broadcast_payload))
                        
                        # Update last_id to track progress
                        last_id = message_id
                        
                        logger.info(f"Processed event: {event_doc['endpoint']} ({message_id.decode()})")
                        
                    except Exception as e:
                        logger.error(f"Error parsing/saving message {message_id}: {e}")
                        # We still move forward to avoid getting stuck on a bad message
                        last_id = message_id
                        
        except Exception as e:
            logger.error(f"Worker Loop Error: {e}")
            await asyncio.sleep(2)  # Avoid tight loop on error

if __name__ == "__main__":
    try:
        asyncio.run(process_events())
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
