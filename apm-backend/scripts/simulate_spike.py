import requests
import time
import random
import sys

def simulate_spike(api_key, project_id, base_url="http://localhost:8000"):
    print(f"🚀 Starting Error Spike Simulation for Project: {project_id}")
    
    endpoints = ["/api/v1/user/login", "/api/v1/payments/checkout", "/api/v1/products/list"]
    
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }

    # Send 50 events, mostly errors
    for i in range(50):
        is_error = random.random() < 0.8  # 80% error rate
        status_code = 500 if is_error else 200
        latency = random.uniform(100, 2000)
        
        payload = {
            "method": "POST" if is_error else "GET",
            "endpoint": random.choice(endpoints),
            "status_code": status_code,
            "response_time_ms": latency,
            "error_message": "Internal Server Error" if is_error else ""
        }
        
        try:
            resp = requests.post(f"{base_url}/api/v1/sdk/events", json=payload, headers=headers)
            print(f"[{i+1}/50] Sent {payload['endpoint']} - Status: {status_code} - Result: {resp.status_code}")
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(0.1) # Small delay

    print("\n✅ Simulation Complete. Wait ~20-30 seconds for the Alert Worker to process and broadcast!")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python simulate_spike.py <API_KEY> <PROJECT_ID>")
    else:
        simulate_spike(sys.argv[1], sys.argv[2])
