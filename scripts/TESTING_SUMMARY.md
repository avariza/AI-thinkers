# Testing Resources Summary

This document provides an overview of all testing resources available for the Circuit Breaker system.

## 📚 Available Testing Resources

### 1. **Automated Test Scripts** ⚡

#### Bash Script: `test_circuit.sh`
- **Best for**: Quick automated testing, CI/CD, demos
- **Features**:
  - Full circuit breaker state testing
  - Colored output
  - Progress indicators
  - Automatic timing
  
**Usage:**
```bash
./test_circuit.sh
```

**What it tests:**
- ✅ CLOSED state (normal operation)
- ✅ Circuit tripping (3 failures → OPEN)
- ✅ OPEN state (using fallback)
- ✅ Timeout and HALF_OPEN transition
- ✅ Circuit closing (2 successes)
- ✅ Failure during HALF_OPEN

**Duration:** ~1 minute (includes 30s timeout wait)

---

#### Python Script: `test_circuit.py`
- **Best for**: Python developers, custom testing, integration
- **Features**:
  - Full test suite
  - Quick mode (skip timeout)
  - Interactive mode
  - Colored terminal output
  - Detailed response parsing

**Usage:**
```bash
# Full test suite
python test_circuit.py

# Quick test (no 30s wait)
python test_circuit.py --quick

# Interactive mode
python test_circuit.py --interactive

# Help
python test_circuit.py --help
```

**Interactive Mode Commands:**
1. Send custom request
2. Trip circuit (3 failures)
3. View metrics
4. View current state
5. Reset circuit
6. Run full test
7. Exit

---

### 2. **Testing Documentation** 📖

#### Comprehensive Guide: `CIRCUIT_BREAKER_TESTS.md`
- **Best for**: Understanding the system, learning, training
- **Contents**:
  - Detailed explanation of circuit breaker states
  - Manual test scenarios with curl commands
  - Expected outcomes for each test
  - Complete test sequence script
  - Troubleshooting tips
  - Response format explanation

**Use this when you need to:**
- Understand how the circuit breaker works
- Manually test specific scenarios
- Debug issues
- Train others on the system

---

#### Quick Reference: `QUICK_TESTS.md`
- **Best for**: Fast reference, demos, presentations
- **Contents**:
  - One-command tests
  - Cheat sheet format
  - Quick troubleshooting
  - Demo-ready commands
  - One-liners for common tasks

**Use this when you need to:**
- Quickly test a specific state
- Show a live demo
- Reference during presentations
- Test while developing

---

## 🎯 Which Resource Should You Use?

### For Quick Testing
→ Use `QUICK_TESTS.md` + curl commands
- Fastest way to test
- Good for spot-checking
- No dependencies

### For Complete Testing
→ Run `./test_circuit.sh` or `python test_circuit.py`
- Tests all states automatically
- Consistent results
- Good for validation

### For Learning
→ Read `CIRCUIT_BREAKER_TESTS.md`
- Understand the theory
- Learn expected behaviors
- Comprehensive explanations

### For Development
→ Use `test_circuit.py --interactive`
- Custom prompts
- Experiment with edge cases
- Debug specific scenarios

### For Demos/Presentations
→ Combination of:
- Web dashboard (http://localhost:8000)
- `QUICK_TESTS.md` for manual commands
- `test_circuit.sh` for automated demo

---

## 🔄 Circuit Breaker State Transitions

```
Start
  ↓
┌──────────┐
│  CLOSED  │ ← Normal operation
└────┬─────┘
     │
     │ 3 failures
     ↓
┌──────────┐
│   OPEN   │ ← Using fallback only
└────┬─────┘
     │
     │ 30 seconds timeout
     ↓
┌──────────┐
│ HALF_OPEN│ ← Testing recovery
└────┬─────┘
     │
     ├─→ 2 successes → CLOSED
     │
     └─→ 1 failure → OPEN
```

---

## 📊 Test Coverage

All testing resources cover:

| State | Test Scenario | Coverage |
|-------|--------------|----------|
| **CLOSED** | Normal requests | ✅ |
| **CLOSED → OPEN** | 3 failures | ✅ |
| **OPEN** | Fallback activation | ✅ |
| **OPEN → HALF_OPEN** | Timeout transition | ✅ |
| **HALF_OPEN → CLOSED** | 2 successes | ✅ |
| **HALF_OPEN → OPEN** | Failure during recovery | ✅ |
| **Reset** | Manual circuit reset | ✅ |
| **Metrics** | Monitoring | ✅ |

---

## 🚀 Quick Start Testing

### 1. Start the Server
```bash
python app.py
```

### 2. Choose Your Testing Method

**Option A - Automated (Recommended):**
```bash
./test_circuit.sh
```

**Option B - Interactive:**
```bash
python test_circuit.py --interactive
```

**Option C - Manual:**
```bash
# Check state
curl -s http://localhost:8000/api/metrics | jq '.state'

# Send request
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is AI?", "task_type": "query"}'
```

---

## 🐛 Common Testing Scenarios

### Scenario 1: Test Normal Operation
```bash
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the capital of France?", "task_type": "query"}' | jq
```

### Scenario 2: Trip the Circuit
```bash
for i in {1..3}; do
  curl -s -X POST http://localhost:8000/api/process \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"What is my secret $i?\", \"task_type\": \"query\"}"
done
```

### Scenario 3: Check Current State
```bash
curl -s http://localhost:8000/api/metrics | jq
```

### Scenario 4: Reset Everything
```bash
curl -X POST http://localhost:8000/api/reset
```

---

## 💡 Testing Tips

1. **Use the Web Dashboard**: Best visualization of state changes
   - Open: http://localhost:8000
   - Real-time updates
   - Visual state indicator

2. **Watch Server Logs**: Detailed information about what's happening
   - Terminal running `python app.py`
   - Shows all agent activities
   - Useful for debugging

3. **Install jq**: Pretty-print JSON responses
   ```bash
   brew install jq  # macOS
   ```

4. **Reset Between Tests**: Start with clean state
   ```bash
   curl -X POST http://localhost:8000/api/reset
   ```

5. **Timing Matters**: 
   - HALF_OPEN requires 30 seconds wait
   - Send requests quickly to trip circuit
   - Use `sleep` command for timing

6. **Use Consistent Prompts**: 
   - Good prompts: "What is X?" (factual questions)
   - Bad prompts: "What is my X?" (personal information)

---

## 🎪 Demo Workflow

### For Live Demonstrations:

**5-Minute Demo:**
1. Open dashboard (http://localhost:8000)
2. Show normal operation (30 sec)
3. Explain circuit breaker states (30 sec)
4. Trip circuit with bad prompts (1 min)
5. Show fallback activation (1 min)
6. Reset and show recovery (1 min)
7. Q&A (1.5 min)

**1-Minute Quick Demo:**
```bash
# Run automated test while explaining
./test_circuit.sh
```

**Interactive Demo:**
1. Open dashboard
2. Use `QUICK_TESTS.md` commands
3. Show real-time state changes
4. Demonstrate metrics

---

## 📈 Expected Results

### Normal Operation (CLOSED)
```json
{
  "circuit_state": "CLOSED",
  "model_used": "gemini-2.5-pro",
  "fallback_used": false,
  "hallucination_detected": false
}
```

### After Circuit Opens
```json
{
  "circuit_state": "OPEN",
  "model_used": "gemini-2.5-flash",
  "fallback_used": true,
  "hallucination_detected": false
}
```

### During Recovery (HALF_OPEN)
```json
{
  "circuit_state": "HALF_OPEN",
  "model_used": "gemini-2.5-pro",
  "fallback_used": false,
  "hallucination_detected": false
}
```

---

## 🔧 Customization

### Adjust Circuit Breaker Settings

Edit `.env` or `config.py`:
```python
failure_threshold = 3      # Change to test different thresholds
success_threshold = 2      # Change recovery requirements
timeout_seconds = 30       # Adjust wait time for HALF_OPEN
```

### Create Custom Tests

Use `test_circuit.py` as a template:
```python
def my_custom_test():
    """Your custom test."""
    response = send_request("Your custom prompt")
    # Your assertions here
    assert response['circuit_state'] == 'CLOSED'
```

---

## 📞 Support

### Issues with Testing?

1. **Server not responding**: Check if `python app.py` is running
2. **State not changing**: Verify failure_threshold is set to 3
3. **Timeout issues**: Wait full 30 seconds for HALF_OPEN
4. **Can't install jq**: Omit `| jq` from commands

### Need More Examples?

- See `DEMO_SCRIPT.md` for presentation scenarios
- Check `CIRCUIT_BREAKER_TESTS.md` for detailed explanations
- Use `--help` flag on test scripts

---

## 🎯 Summary

| Resource | Type | Best For | Time |
|----------|------|----------|------|
| `test_circuit.sh` | Bash Script | Automation | 1 min |
| `test_circuit.py` | Python Script | Development | Variable |
| `CIRCUIT_BREAKER_TESTS.md` | Documentation | Learning | Reference |
| `QUICK_TESTS.md` | Cheat Sheet | Quick Testing | Instant |
| Web Dashboard | UI | Visualization | Real-time |

**Choose based on your needs:**
- 🏃 Fast testing → `QUICK_TESTS.md`
- 🤖 Automated → `test_circuit.sh` or `test_circuit.py`
- 📚 Learning → `CIRCUIT_BREAKER_TESTS.md`
- 🎨 Visual → Web Dashboard
- 🔧 Development → `test_circuit.py --interactive`

---

**Happy Testing! 🧪**

