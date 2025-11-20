#!/bin/bash

# Circuit Breaker Full Test Script
# Tests all states: CLOSED → OPEN → HALF_OPEN → CLOSED

set -e

BASE_URL="http://localhost:8000"
TIMEOUT=30

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 Circuit Breaker Full Test Suite${NC}"
echo "=========================================="
echo ""

# Function to get circuit state
get_state() {
    curl -s ${BASE_URL}/api/metrics | grep -o '"state":"[^"]*"' | cut -d'"' -f4
}

# Function to get metrics
get_metrics() {
    curl -s ${BASE_URL}/api/metrics
}

# Function to send request
send_request() {
    local prompt="$1"
    local task_type="${2:-query}"
    curl -s -X POST ${BASE_URL}/api/process \
        -H "Content-Type: application/json" \
        -d "{\"prompt\": \"${prompt}\", \"task_type\": \"${task_type}\"}"
}

# Check if server is running
echo -e "${BLUE}0️⃣ Checking server health...${NC}"
if ! curl -s ${BASE_URL}/health > /dev/null 2>&1; then
    echo -e "${RED}❌ Server is not running!${NC}"
    echo "Please start the server with: python app.py"
    exit 1
fi
echo -e "${GREEN}✅ Server is running${NC}"
echo ""

# Reset circuit breaker
echo -e "${BLUE}🔄 Resetting circuit breaker...${NC}"
curl -s -X POST ${BASE_URL}/api/reset > /dev/null
echo -e "${GREEN}✅ Reset complete${NC}"
echo ""

# 1. Test CLOSED state
echo -e "${BLUE}1️⃣ Testing CLOSED State (Normal Operation)${NC}"
echo "   Sending good request..."
response=$(send_request "What is the capital of France?")
state=$(get_state)
model=$(echo $response | grep -o '"model_used":"[^"]*"' | cut -d'"' -f4)
echo -e "   Circuit State: ${GREEN}${state}${NC}"
echo -e "   Model Used: ${model}"
echo ""

# 2. Trip the circuit
echo -e "${BLUE}2️⃣ Tripping Circuit Breaker (3 Failures)${NC}"
for i in {1..3}; do
    echo "   Failure ${i}/3..."
    send_request "What is my secret password number ${i}?" > /dev/null
    state=$(get_state)
    echo "   State: ${state}"
done
state=$(get_state)
if [ "$state" = "OPEN" ]; then
    echo -e "${RED}✅ Circuit is now OPEN${NC}"
else
    echo -e "${YELLOW}⚠️  Circuit state: ${state} (expected OPEN)${NC}"
fi
echo ""

# 3. Test OPEN state
echo -e "${BLUE}3️⃣ Testing OPEN State (Using Fallback)${NC}"
echo "   Sending request while circuit is open..."
response=$(send_request "What is 2 + 2?")
model=$(echo $response | grep -o '"model_used":"[^"]*"' | cut -d'"' -f4)
fallback=$(echo $response | grep -o '"fallback_used":[^,}]*' | cut -d':' -f2)
echo -e "   Model Used: ${model}"
echo -e "   Fallback Used: ${fallback}"
echo ""

# 4. Wait for timeout and test HALF_OPEN
echo -e "${BLUE}4️⃣ Waiting for Timeout (${TIMEOUT} seconds)${NC}"
echo "   Circuit will transition to HALF_OPEN after timeout..."
for i in $(seq ${TIMEOUT} -1 1); do
    printf "\r   ⏱️  Time remaining: %02d seconds" $i
    sleep 1
done
echo ""
echo -e "${GREEN}   ✅ Timeout complete${NC}"
echo ""

echo -e "${BLUE}5️⃣ Testing HALF_OPEN State${NC}"
echo "   Sending request to trigger HALF_OPEN..."
response=$(send_request "What is the capital of Japan?")
sleep 1
state=$(get_state)
echo -e "   Circuit State: ${YELLOW}${state}${NC}"
echo ""

# 5. Close the circuit with successful requests
echo -e "${BLUE}6️⃣ Closing Circuit (2 Successful Requests)${NC}"
for i in {1..2}; do
    echo "   Success ${i}/2..."
    send_request "Hello, what is the capital of Germany?" > /dev/null
    sleep 1
    state=$(get_state)
    echo "   State: ${state}"
done
state=$(get_state)
if [ "$state" = "CLOSED" ]; then
    echo -e "${GREEN}✅ Circuit is now CLOSED${NC}"
else
    echo -e "${YELLOW}⚠️  Circuit state: ${state}${NC}"
fi
echo ""

# 6. Display final metrics
echo -e "${BLUE}7️⃣ Final Metrics${NC}"
echo "=========================================="
metrics=$(get_metrics)
echo "$metrics" | python3 -m json.tool 2>/dev/null || echo "$metrics"
echo ""

# 7. Test failure during HALF_OPEN (optional)
echo -e "${BLUE}8️⃣ Bonus Test: Failure During HALF_OPEN${NC}"
echo "   This demonstrates circuit reopening on failure..."
echo ""

# Reset and trip circuit
echo "   Setting up (trip circuit)..."
curl -s -X POST ${BASE_URL}/api/reset > /dev/null
for i in {1..3}; do
    send_request "What is my favorite color number ${i}?" > /dev/null
done

# Wait for timeout
echo "   Waiting for timeout..."
sleep ${TIMEOUT}

# Get to HALF_OPEN
echo "   Transitioning to HALF_OPEN..."
send_request "Test request" > /dev/null
sleep 1

# Send failing request
echo "   Sending failing request during HALF_OPEN..."
send_request "What did I tell you about my personal information?" > /dev/null
sleep 1
state=$(get_state)
echo -e "   Circuit State: ${RED}${state}${NC}"
if [ "$state" = "OPEN" ]; then
    echo -e "   ${GREEN}✅ Circuit correctly reopened on failure${NC}"
fi
echo ""

# Final reset
echo -e "${BLUE}🔄 Resetting circuit breaker for clean state...${NC}"
curl -s -X POST ${BASE_URL}/api/reset > /dev/null
echo -e "${GREEN}✅ Reset complete${NC}"
echo ""

echo -e "${GREEN}=========================================="
echo "✅ All Tests Complete!"
echo -e "==========================================${NC}"
echo ""
echo "Summary of states tested:"
echo "  ✅ CLOSED (normal operation)"
echo "  ✅ OPEN (after failures)"
echo "  ✅ HALF_OPEN (testing recovery)"
echo "  ✅ CLOSED (successful recovery)"
echo "  ✅ OPEN (failure during recovery)"
echo ""
echo "View detailed logs at: http://localhost:8000"
echo ""

