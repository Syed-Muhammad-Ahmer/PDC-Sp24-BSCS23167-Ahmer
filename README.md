# PDC-Assignment 2
Syed Muhammad Ahmer - BSCS23167

This repository contains my solution for Part 3 of the Building
Resilient Distributed Systems assignment.

I chose to tackle Problem 3, Fault Tolerance by implementing a Circuit Breaker
in FastAPI. This pattern prevents our entire application from hanging when a
critical but external service (like an LLM API) fails or becomes slow, making
our system much more resilient.

How to Run the Demonstration

Follow these steps to see the Circuit Breaker in action.

1. Set Up Your Environment

First, let's get the necessary Python libraries installed. From your terminal,
run:
```
pip install fastapi uvicorn httpx
```
2. Start the FastAPI Server

In your first terminal window, start the Uvicorn server. This will host our API
and is the "backend" that we are protecting.
```
uvicorn main:app --reload
```
You should see a message confirming that the "Application startup is complete."

3. Run the Test Script

Now, in a second terminal window, run the test script. This script will act like
a user, first showing the system is healthy, then simulating an LLM API crash to
prove that our Circuit Breaker handles the failure gracefully.
```
python test_circuit_breaker.py
```
What to Expect in the Output

The test script is designed to be self-explanatory. As it runs, you will see it
progress through four phases in the terminal:

  - Phase 1: Shows the API working normally under healthy conditions.
  - Phase 2: Simulates the LLM API hanging, causing our app to time out.
  - Phase 3: Proves the fix! The Circuit Breaker "opens" and provides an instant
    fallback response, saving the server from getting stuck.
  - Phase 4: Shows the system automatically recovering and returning to a
    healthy state after a cooldown period.

---
