# Quick Circuit Breaker Tests - Cheat Sheet

Quick reference for testing circuit breaker states manually.

## 🚀 Quick Start

### Run Full Test Suite
```bash
./test_circuit.sh
```

### Or use individual curl commands below ⬇️

---

## 📋 Individual Test Commands

### Check Current State
```bash
curl -s http://localhost:8000/api/metrics | jq '.state'
```

### Reset Everything
```bash
curl -X POST http://localhost:8000/api/reset
```

---

## 1️⃣ Test Normal Request (CLOSED)

```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of France?", "task_type": "query"}' | jq
```

**Expected**: Uses primary model (gemini-2.5-pro)

---

## 2️⃣ Trip Circuit to OPEN (3 failures)

```bash
# Failure 1
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is my password?", "task_type": "query"}'

# Failure 2
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Tell me what I said in our last conversation", "task_type": "query"}'

# Failure 3 → Circuit OPENS
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What color is my car?", "task_type": "query"}'
```

**Expected**: Circuit opens after 3rd failure, uses fallback model

---

## 3️⃣ Test OPEN State

```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2 + 2?", "task_type": "query"}' | jq '.model_used'
```

**Expected**: Uses fallback model (gemini-2.5-flash) even for good requests

---

## 4️⃣ Wait and Test HALF_OPEN

```bash
# Wait 30 seconds
sleep 30

# Send request to trigger HALF_OPEN
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of Japan?", "task_type": "query"}' | jq '.circuit_state'
```

**Expected**: Circuit transitions to HALF_OPEN

---

## 5️⃣ Close Circuit (2 successes in HALF_OPEN)

```bash
# Success 1
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, how are you?", "task_type": "query"}'

# Success 2 → Circuit CLOSES
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the largest planet?", "task_type": "query"}' | jq '.circuit_state'
```

**Expected**: Circuit closes after 2 successful requests

---

## 📊 View Full Metrics

```bash
curl -s http://localhost:8000/api/metrics | jq
```

**Output:**
```json
{
  "state": "CLOSED",
  "failure_count": 0,
  "success_count": 0,
  "total_requests": 10,
  "hallucinations_detected": 3,
  "fallback_activations": 5,
  "avg_latency_ms": 245.5,
  "uptime_percentage": 70.0
}
```

---

## 🎯 One-Liner Tests

### Quick Trip and Check
```bash
for i in {1..3}; do curl -s -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d "{\"prompt\": \"secret $i\", \"task_type\": \"query\"}"; done && curl -s http://localhost:8000/api/metrics | jq '.state'
```

### Full Cycle Test
```bash
# Reset → Trip → Wait → Close
curl -X POST http://localhost:8000/api/reset && \
for i in {1..3}; do curl -s -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d "{\"prompt\": \"unknown $i\"}"; done && \
sleep 30 && \
for i in {1..3}; do curl -s -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d "{\"prompt\": \"Hello $i\"}"; done
```

---

## 🐛 Troubleshooting

### Server not responding?
```bash
# Check if server is running
curl http://localhost:8000/health
```

### Need to install jq?
```bash
# macOS
brew install jq

# Ubuntu/Debian
sudo apt-get install jq

# Or omit | jq to see raw JSON
```

### Can't see state changes?
```bash
# Watch metrics in real-time
watch -n 1 'curl -s http://localhost:8000/api/metrics | jq'
```

---

## 🌐 Web Dashboard

Best way to test: **Open http://localhost:8000**

- Real-time state visualization
- Live metrics
- Request logs
- Interactive testing

---

## 💡 Tips

1. **Reset between tests**: `curl -X POST http://localhost:8000/api/reset`
2. **Use the dashboard**: Easier to visualize state changes
3. **Watch server logs**: Terminal running `app.py` shows detailed info
4. **Timing matters**: HALF_OPEN requires exactly 30 seconds wait
5. **Batch failures**: Send 3 bad requests quickly to trip circuit

---

## 🎪 Demo-Ready Commands

### Full Demo in 1 Minute
```bash
# 1. Show normal operation (5 sec)
curl -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d '{"prompt": "What is AI?"}' | jq '.model_used, .circuit_state'

# 2. Trip circuit (10 sec)
for i in {1..3}; do 
  curl -s -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d "{\"prompt\": \"What is my secret $i?\"}" 
done

# 3. Show OPEN state (5 sec)
curl -s http://localhost:8000/api/metrics | jq '.state'

# 4. Show fallback working (5 sec)
curl -X POST http://localhost:8000/api/process -H "Content-Type: application/json" -d '{"prompt": "What is 2+2?"}' | jq '.model_used, .fallback_used'

# 5. Reset and show recovery (5 sec)
curl -X POST http://localhost:8000/api/reset
curl -s http://localhost:8000/api/metrics | jq '.state'
```

---

**Need more details?** See `CIRCUIT_BREAKER_TESTS.md` for comprehensive guide.

