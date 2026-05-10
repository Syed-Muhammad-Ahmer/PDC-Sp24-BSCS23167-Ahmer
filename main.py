import time
import asyncio
from fastapi import FastAPI, Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI()

 
class StudentIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        response.headers["X-Student-ID"] = "[BSCS23167]"
        return response

app.add_middleware(StudentIDMiddleware)

 
class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=10):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout  
        self.failures = 0
        self.last_failure_time = None
        self.state = "CLOSED"   

    async def call(self, func, *args, **kwargs):
        # Check if circuit is OPEN
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = "HALF-OPEN"
                print("[CIRCUIT BREAKER] State changed to HALF-OPEN. Testing API...")
            else:
                print("[CIRCUIT BREAKER] Circuit OPEN. Short-circuiting request.")
                return {"status": "fallback", "data": "LLM Service is currently overwhelmed. Please try again later."}

        try:
             
            result = await asyncio.wait_for(func(*args, **kwargs), timeout=2.0)
            
           
            if self.state == "HALF-OPEN":
                print("[CIRCUIT BREAKER] LLM recovered. State changed to CLOSED.")
                self.state = "CLOSED"
                self.failures = 0
                
            return {"status": "success", "data": result}
        
        except (asyncio.TimeoutError, Exception) as e:
            self.failures += 1
            self.last_failure_time = time.time()
            print(f"[CIRCUIT BREAKER] Call failed. Failure count: {self.failures}")
            
            if self.failures >= self.failure_threshold:
                if self.state != "OPEN":
                    print("[CIRCUIT BREAKER] Threshold reached. State changed to OPEN.")
                self.state = "OPEN"
                
            raise HTTPException(status_code=503, detail="External LLM API Timeout")

 
llm_circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=8)

 
async def mock_llm_call(fail: bool = False):
        
    if fail:
        await asyncio.sleep(5) 
    else:
        await asyncio.sleep(0.5) 
        
    return "This is the generated text from the LLM."

@app.get("/api/generate")
async def generate_text(fail: bool = False):
    """Endpoint that users hit to generate text via the LLM"""
    response = await llm_circuit_breaker.call(mock_llm_call, fail=fail)
    return response

@app.get("/api/naive")
async def naive_generate(fail: bool = False):
    """Endpoint to demonstrate the system hanging without a circuit breaker (BEFORE STATE)"""
    if fail:
        await asyncio.sleep(20) 
    return {"status": "success", "data": "LLM responded."}