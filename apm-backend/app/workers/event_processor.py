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
            if not redis:
                logger.warning("Redis is offline. Event processor waiting...")
                await asyncio.sleep(5)
                redis = await get_redis_client()
                continue

            streams = await redis.xread({stream_key: last_id}, count=10, block=5000)
            
            if not streams:
                continue
                
            for stream, messages in streams:
                for message_id, data in messages:
                    try:
                        # 1. Parse Data
                        project_id = data[b"project_id"].decode("utf-8")
                        method = data[b"method"].decode("utf-8")
                        endpoint = data[b"endpoint"].decode("utf-8")
                        status_code = int(data[b"status_code"])
                        response_time = float(data[b"response_time_ms"])
                        error_msg = data[b"error_message"].decode("utf-8")
                        
                        # 2. Classification Logic
                        is_error = status_code >= 400
                        latency_bucket = "fast"
                        if response_time > 1000:
                            latency_bucket = "slow"
                        elif response_time > 300:
                            latency_bucket = "moderate"

                        event_doc = {
                            "project_id": project_id,
                            "method": method,
                            "endpoint": endpoint,
                            "status_code": status_code,
                            "response_time_ms": response_time,
                            "error_message": error_msg,
                            "latency_bucket": latency_bucket,
                            "is_error": is_error,
                            "tags": json.loads(data[b"tags"].decode("utf-8")),
                            "timestamp": datetime.fromisoformat(data[b"timestamp"].decode("utf-8"))
                        }
                        
                        # 3. Store in MongoDB
                        await collection.insert_one(event_doc)
                        
                        # 4. Eager Pre-aggregation (Redis Counters)
                        stats_key = f"stats:{project_id}:today"
                        async with redis.pipeline(transaction=True) as pipe:
                            pipe.hincrby(stats_key, "total_requests", 1)
                            if is_error:
                                pipe.hincrby(stats_key, "total_errors", 1)
                            pipe.hincrby(stats_key, f"bucket:{latency_bucket}", 1)
                            pipe.hincrbyfloat(stats_key, "total_response_time", response_time)
                            pipe.expire(stats_key, 86400) # 24h TTL
                            await pipe.execute()

                        # 5. SMART BROADCAST: Burst Protection
                        # Only broadcast if we haven't sent too many events recently for this project
                        broadcast_lock_key = f"ws:throttle:{project_id}"
                        can_broadcast = True
                        if redis:
                            # Limit to 10 broadcasts per second per project
                            current_count = await redis.incr(broadcast_lock_key)
                            if current_count == 1:
                                await redis.expire(broadcast_lock_key, 1)
                            if current_count > 10:
                                can_broadcast = False
                        
                        if can_broadcast:
                            from app.logic import ws_logic
                            await ws_logic.broadcast(project_id, {
                                "type": "new_event",
                                "data": {
                                    "id": str(event_doc["_id"]),
                                    "method": method,
                                    "endpoint": endpoint,
                                    "status_code": status_code,
                                    "response_time_ms": response_time,
                                    "latency_bucket": latency_bucket,
                                    "is_error": is_error,
                                    "timestamp": event_doc["timestamp"].isoformat()
                                }
                            })
                        
                        # Update last_id
                        last_id = message_id
                        logger.info(f"Processed event: {endpoint} ({latency_bucket})")
                        
                    except Exception as e:
                        logger.error(f"Error parsing/saving message {message_id}: {e}")
                        last_id = message_id
                        
        except Exception as e:
            logger.error(f"Worker Loop Error: {e}")
            await asyncio.sleep(2)  # Avoid tight loop on error

if __name__ == "__main__":
    try:
        asyncio.run(process_events())
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
