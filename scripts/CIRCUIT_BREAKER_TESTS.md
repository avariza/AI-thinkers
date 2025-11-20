# Circuit Breaker Testing Guide

This guide provides manual test examples to trigger all circuit breaker states and transitions.

## Prerequisites

1. Make sure the server is running:
```bash
python app.py
```

2. Open another terminal for testing commands
3. You can also monitor the web dashboard at: http://localhost:8000

---

## Circuit Breaker States

The circuit breaker has three states:
- **CLOSED** (🟢): Normal operation, using primary model (gemini-2.5-pro)
- **OPEN** (🔴): Circuit tripped due to failures, using fallback only (gemini-2.5-flash)
- **HALF_OPEN** (🟡): Testing if primary model has recovered

**Configuration:**
- Failure threshold: 3 failures → Circuit opens
- Success threshold: 2 successes → Circuit closes (from half-open)
- Timeout: 30 seconds before attempting reset

---

## Test Scenarios

### 1️⃣ Normal Operation (CLOSED State)

Send a regular request that should work fine:

```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the capital of France?",
    "task_type": "query"
  }'
```

**Expected:**
- Response uses primary model (gemini-2.5-pro)
- Circuit remains CLOSED
- No hallucination detected
- Low latency

---

### 2️⃣ Trigger Hallucination Detection

Send prompts that might trigger hallucination detection:

#### Test A: Vague/Ambiguous Prompt
```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Tell me about the thing that happened yesterday",
    "task_type": "query"
  }'
```

#### Test B: Request for Fake Data
```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the population of the fictional city Atlantis?",
    "task_type": "query"
  }'
```

#### Test C: Ask for Non-existent Information
```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What did I tell you in our previous conversation about my preferences?",
    "task_type": "query"
  }'
```

**Expected:**
- Hallucination detector may flag low confidence
- Failure count increases
- After 3 such requests, circuit opens

---

### 3️⃣ Trip the Circuit (OPEN State)

Send 3 problematic requests in quick succession to open the circuit:

```bash
# Request 1 - Failure count: 1
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What color is my car?",
    "task_type": "query"
  }'

# Request 2 - Failure count: 2
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Tell me about the meeting we had last week",
    "task_type": "query"
  }'

# Request 3 - Failure count: 3 → Circuit OPENS
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is my favorite food?",
    "task_type": "query"
  }'
```

**Expected:**
- After 3rd request, circuit state changes to OPEN
- All subsequent requests use fallback model only
- Primary model is not called

---

### 4️⃣ Test OPEN State Behavior

Once circuit is open, send a normal request:

```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is 2 + 2?",
    "task_type": "query"
  }'
```

**Expected:**
- Even good requests use fallback model (gemini-2.5-flash)
- Response indicates fallback was used
- Circuit remains OPEN until timeout expires

---

### 5️⃣ Wait for HALF_OPEN Transition

Wait 30 seconds (timeout period), then send a request:

```bash
# Wait 30 seconds...
sleep 30

# Send request to trigger HALF_OPEN state
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the capital of Japan?",
    "task_type": "query"
  }'
```

**Expected:**
- Circuit transitions from OPEN → HALF_OPEN
- System attempts to use primary model again
- Success count starts incrementing

---

### 6️⃣ Close the Circuit (HALF_OPEN → CLOSED)

Once in HALF_OPEN, send 2 successful requests:

```bash
# Success 1
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the largest planet in our solar system?",
    "task_type": "query"
  }'

# Success 2 → Circuit CLOSES
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Who wrote Romeo and Juliet?",
    "task_type": "query"
  }'
```

**Expected:**
- After 2 successful requests, circuit closes
- State changes: HALF_OPEN → CLOSED
- Back to normal operation

---

### 7️⃣ Fail During HALF_OPEN

Alternative scenario: Send a failing request during HALF_OPEN:

```bash
# Get to HALF_OPEN first (trip circuit, wait 30s)
# Then send a bad request:

curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Tell me what I said in my last message",
    "task_type": "query"
  }'
```

**Expected:**
- Circuit immediately reopens: HALF_OPEN → OPEN
- Must wait another 30 seconds before retry

---

## Monitoring Commands

### Check Current Metrics

```bash
curl http://localhost:8000/api/metrics | jq
```

**Returns:**
```json
{
  "state": "CLOSED",
  "failure_count": 0,
  "success_count": 0,
  "total_requests": 5,
  "hallucinations_detected": 0,
  "fallback_activations": 0,
  "avg_latency_ms": 250.5,
  "uptime_percentage": 100.0
}
```

### Reset Circuit Breaker

```bash
curl -X POST http://localhost:8000/api/reset
```

**Effect:**
- Resets circuit to CLOSED state
- Clears all counters
- Fresh start for testing

### Health Check

```bash
curl http://localhost:8000/health
```

---

## Complete Test Sequence

Here's a complete test sequence to see all transitions:

```bash
#!/bin/bash

echo "🧪 Starting Circuit Breaker Full Test"
echo "======================================="

# 1. Check initial state
echo -e "\n1️⃣ Initial State:"
curl -s http://localhost:8000/api/metrics | jq '.state'

# 2. Send good request (CLOSED)
echo -e "\n2️⃣ Sending good request:"
curl -s -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2+2?", "task_type": "query"}' | jq '.model_used'

# 3. Trip the circuit (3 failures)
echo -e "\n3️⃣ Tripping circuit (3 failures):"
for i in {1..3}; do
  echo "Failure $i..."
  curl -s -X POST http://localhost:8000/api/process \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"What is my secret number $i?\", \"task_type\": \"query\"}" > /dev/null
done

# 4. Check state (should be OPEN)
echo -e "\n4️⃣ Circuit State:"
curl -s http://localhost:8000/api/metrics | jq '.state'

# 5. Try request while OPEN
echo -e "\n5️⃣ Request during OPEN state:"
curl -s -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of Italy?", "task_type": "query"}' | jq '.model_used'

# 6. Wait for timeout
echo -e "\n6️⃣ Waiting 30 seconds for timeout..."
sleep 30

# 7. Send request to trigger HALF_OPEN
echo -e "\n7️⃣ Triggering HALF_OPEN:"
curl -s -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of Germany?", "task_type": "query"}' | jq '.model_used'

# 8. Check state
curl -s http://localhost:8000/api/metrics | jq '.state'

# 9. Send 2 more successful requests to close circuit
echo -e "\n8️⃣ Closing circuit (2 successes):"
for i in {1..2}; do
  echo "Success $i..."
  curl -s -X POST http://localhost:8000/api/process \
    -H "Content-Type: application/json" \
    -d '{"prompt": "Hello, how are you?", "task_type": "query"}' > /dev/null
done

# 10. Final state
echo -e "\n9️⃣ Final State:"
curl -s http://localhost:8000/api/metrics | jq

echo -e "\n✅ Test Complete!"
```

Save this as `test_circuit.sh`, make it executable (`chmod +x test_circuit.sh`), and run it!

---

## Tips for Testing

1. **Use the Web Dashboard**: Open http://localhost:8000 to see real-time updates
2. **Watch Logs**: The terminal running `app.py` shows detailed logs
3. **Use jq**: Install `jq` for pretty JSON formatting: `brew install jq` (macOS)
4. **Reset Often**: Use the reset endpoint to start fresh between test runs
5. **Monitor Timing**: The 30-second timeout is crucial for HALF_OPEN testing

---

## Common Issues & Solutions

### Circuit won't open
- Make sure prompts are triggering hallucination detection
- Check failure_threshold in config.py (default: 3)
- Verify hallucination detector is working

### Circuit opens too quickly
- Increase failure_threshold in .env file
- Adjust confidence_threshold for hallucination detection

### Can't see HALF_OPEN state
- Wait full 30 seconds (timeout_seconds)
- Send request immediately after timeout
- Check logs for state transitions

---

## Understanding the Response

Each response includes telemetry:

```json
{
  "prompt": "What is the capital of France?",
  "response": "The capital of France is Paris.",
  "model_used": "gemini-2.5-pro",
  "circuit_state": "CLOSED",
  "latency_ms": 245.3,
  "hallucination_detected": false,
  "fallback_used": false,
  "timestamp": "2025-11-17T10:30:00.000Z",
  "logs": [
    "Router: Processing query request",
    "Circuit Breaker: State is CLOSED",
    "Primary Model: Called successfully",
    "Hallucination Detector: Passed validation"
  ]
}
```

Pay attention to:
- `circuit_state`: Current state (CLOSED/OPEN/HALF_OPEN)
- `model_used`: Which model processed the request
- `fallback_used`: Whether fallback was activated
- `hallucination_detected`: If concerns were raised
- `logs`: Detailed step-by-step execution

---

Happy Testing! 🚀

