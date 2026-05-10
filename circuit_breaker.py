import httpx
import time

API_URL = "http://127.0.0.1:8000/api/generate"

def test_circuit_breaker():
    with httpx.Client() as client:
        print("--- PHASE 1: Normal Operation ---")
        for _ in range(2):
            res = client.get(API_URL)
            print(f"Normal Request: {res.json()} | Header X-Student-ID: {res.headers.get('X-Student-ID')}")

        print("\n--- PHASE 2: Simulating LLM API Hang (Triggering Timeout & Open Circuit) ---")
        
        for i in range(3):
            try:
                res = client.get(f"{API_URL}?fail=true", timeout=5.0)
                print(f"Failing Request {i+1}: {res.status_code} - {res.json()}")
            except httpx.ReadTimeout:
                print(f"Failing Request {i+1}: Timeout")

        print("\n--- PHASE 3: Fallback (Circuit is OPEN) ---")
        
        start_time = time.time()
        res = client.get(API_URL) 
        duration = time.time() - start_time
        print(f"Fallback Request completed in {duration:.4f}s")
        print(f"Response: {res.json()} | Header X-Student-ID: {res.headers.get('X-Student-ID')}")
        
        print("\n--- PHASE 4: Wait for Recovery (HALF-OPEN -> CLOSED) ---")
        print("Waiting 9 seconds for circuit to cool down...")
        time.sleep(9)
        
        res = client.get(API_URL) 
        print(f"Recovery Request: {res.json()}")

if __name__ == "__main__":
    test_circuit_breaker()