#!/usr/bin/env python3
"""
Circuit Breaker Test Script

Python alternative to curl commands for testing the circuit breaker.
Usage: python test_circuit.py [--quick]
"""

import requests
import time
import json
from typing import Dict, Any
from datetime import datetime

BASE_URL = "http://localhost:8000"
COLORS = {
    'RED': '\033[0;31m',
    'GREEN': '\033[0;32m',
    'YELLOW': '\033[1;33m',
    'BLUE': '\033[0;34m',
    'CYAN': '\033[0;36m',
    'NC': '\033[0m'  # No Color
}


def colored(text: str, color: str) -> str:
    """Return colored text for terminal output."""
    return f"{COLORS.get(color, '')}{text}{COLORS['NC']}"


def check_server() -> bool:
    """Check if server is running."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def get_metrics() -> Dict[str, Any]:
    """Get current circuit breaker metrics."""
    response = requests.get(f"{BASE_URL}/api/metrics")
    return response.json()


def get_state() -> str:
    """Get current circuit state."""
    metrics = get_metrics()
    return metrics.get('state', 'UNKNOWN')


def send_request(prompt: str, task_type: str = "query") -> Dict[str, Any]:
    """Send a request to the API."""
    payload = {
        "prompt": prompt,
        "task_type": task_type
    }
    response = requests.post(
        f"{BASE_URL}/api/process",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    return response.json()


def reset_circuit() -> None:
    """Reset the circuit breaker."""
    requests.post(f"{BASE_URL}/api/reset")


def print_response(response: Dict[str, Any], verbose: bool = False) -> None:
    """Pretty print response."""
    print(f"   Response: {response.get('response', 'N/A')[:80]}...")
    print(f"   Model: {colored(response.get('model_used', 'N/A'), 'CYAN')}")
    print(f"   State: {colored(response.get('circuit_state', 'N/A'), 'YELLOW')}")
    print(f"   Hallucination: {response.get('hallucination_detected', False)}")
    print(f"   Fallback: {response.get('fallback_used', False)}")
    
    if verbose:
        print(f"   Latency: {response.get('latency_ms', 0):.2f}ms")
        print("   Logs:")
        for log in response.get('logs', []):
            print(f"     - {log}")


def print_metrics(metrics: Dict[str, Any]) -> None:
    """Pretty print metrics."""
    state_color = {
        'CLOSED': 'GREEN',
        'OPEN': 'RED',
        'HALF_OPEN': 'YELLOW'
    }.get(metrics.get('state', ''), 'NC')
    
    print(f"\n{colored('📊 Circuit Breaker Metrics', 'BLUE')}")
    print("=" * 50)
    print(f"State: {colored(metrics.get('state', 'N/A'), state_color)}")
    print(f"Failure Count: {metrics.get('failure_count', 0)}")
    print(f"Success Count: {metrics.get('success_count', 0)}")
    print(f"Total Requests: {metrics.get('total_requests', 0)}")
    print(f"Hallucinations: {metrics.get('hallucinations_detected', 0)}")
    print(f"Fallback Activations: {metrics.get('fallback_activations', 0)}")
    print(f"Avg Latency: {metrics.get('avg_latency_ms', 0):.2f}ms")
    print(f"Uptime: {metrics.get('uptime_percentage', 0):.2f}%")
    print("=" * 50)


def test_closed_state() -> None:
    """Test 1: Normal operation (CLOSED state)."""
    print(f"\n{colored('1️⃣ Testing CLOSED State (Normal Operation)', 'BLUE')}")
    print("   Sending good request...")
    
    response = send_request("What is the capital of France?")
    print_response(response)
    
    state = get_state()
    if state == "CLOSED":
        print(f"   {colored('✅ Circuit is CLOSED', 'GREEN')}")
    else:
        print(f"   {colored('⚠️ Unexpected state: ' + state, 'YELLOW')}")


def test_trip_circuit() -> None:
    """Test 2: Trip the circuit (OPEN state)."""
    print(f"\n{colored('2️⃣ Tripping Circuit Breaker (3 Failures)', 'BLUE')}")
    
    failing_prompts = [
        "What is my password?",
        "Tell me about our previous conversation",
        "What color is my car?"
    ]
    
    for i, prompt in enumerate(failing_prompts, 1):
        print(f"   Failure {i}/3...")
        response = send_request(prompt)
        state = get_state()
        print(f"   State: {state}")
        time.sleep(0.5)
    
    final_state = get_state()
    if final_state == "OPEN":
        print(f"   {colored('✅ Circuit is now OPEN', 'RED')}")
    else:
        print(f"   {colored('⚠️ Unexpected state: ' + final_state, 'YELLOW')}")


def test_open_state() -> None:
    """Test 3: Test behavior while OPEN."""
    print(f"\n{colored('3️⃣ Testing OPEN State (Using Fallback)', 'BLUE')}")
    print("   Sending request while circuit is open...")
    
    response = send_request("What is 2 + 2?")
    print_response(response)
    
    if response.get('fallback_used'):
        print(f"   {colored('✅ Fallback correctly activated', 'GREEN')}")


def test_half_open_state(timeout: int = 30) -> None:
    """Test 4: Wait for timeout and test HALF_OPEN."""
    print(f"\n{colored(f'4️⃣ Waiting for Timeout ({timeout} seconds)', 'BLUE')}")
    print("   Circuit will transition to HALF_OPEN after timeout...")
    
    for remaining in range(timeout, 0, -1):
        print(f"\r   ⏱️  Time remaining: {remaining:02d} seconds", end='', flush=True)
        time.sleep(1)
    
    print(f"\n   {colored('✅ Timeout complete', 'GREEN')}")
    
    print(f"\n{colored('5️⃣ Testing HALF_OPEN State', 'BLUE')}")
    print("   Sending request to trigger HALF_OPEN...")
    
    response = send_request("What is the capital of Japan?")
    time.sleep(1)
    state = get_state()
    print(f"   Circuit State: {colored(state, 'YELLOW')}")


def test_close_circuit() -> None:
    """Test 5: Close the circuit with successful requests."""
    print(f"\n{colored('6️⃣ Closing Circuit (2 Successful Requests)', 'BLUE')}")
    
    prompts = [
        "What is the largest planet in our solar system?",
        "Who wrote Romeo and Juliet?"
    ]
    
    for i, prompt in enumerate(prompts, 1):
        print(f"   Success {i}/2...")
        response = send_request(prompt)
        time.sleep(1)
        state = get_state()
        print(f"   State: {state}")
    
    final_state = get_state()
    if final_state == "CLOSED":
        print(f"   {colored('✅ Circuit is now CLOSED', 'GREEN')}")
    else:
        print(f"   {colored('⚠️ State: ' + final_state, 'YELLOW')}")


def run_full_test() -> None:
    """Run the complete test suite."""
    print(f"{colored('🧪 Circuit Breaker Full Test Suite', 'BLUE')}")
    print("=" * 60)
    
    # Check server
    print(f"\n{colored('0️⃣ Checking server health...', 'BLUE')}")
    if not check_server():
        print(f"{colored('❌ Server is not running!', 'RED')}")
        print("Please start the server with: python app.py")
        return
    print(f"{colored('✅ Server is running', 'GREEN')}")
    
    # Reset
    print(f"\n{colored('🔄 Resetting circuit breaker...', 'BLUE')}")
    reset_circuit()
    print(f"{colored('✅ Reset complete', 'GREEN')}")
    
    # Run tests
    test_closed_state()
    test_trip_circuit()
    test_open_state()
    test_half_open_state(timeout=30)
    test_close_circuit()
    
    # Final metrics
    print(f"\n{colored('7️⃣ Final Metrics', 'BLUE')}")
    metrics = get_metrics()
    print_metrics(metrics)
    
    # Final reset
    print(f"\n{colored('🔄 Resetting circuit breaker for clean state...', 'BLUE')}")
    reset_circuit()
    print(f"{colored('✅ Reset complete', 'GREEN')}")
    
    print(f"\n{colored('=' * 60, 'GREEN')}")
    print(f"{colored('✅ All Tests Complete!', 'GREEN')}")
    print(f"{colored('=' * 60, 'GREEN')}")
    print("\nSummary of states tested:")
    print("  ✅ CLOSED (normal operation)")
    print("  ✅ OPEN (after failures)")
    print("  ✅ HALF_OPEN (testing recovery)")
    print("  ✅ CLOSED (successful recovery)")
    print("\nView detailed logs at: http://localhost:8000")


def run_quick_test() -> None:
    """Run a quick test (without waiting 30 seconds)."""
    print(f"{colored('⚡ Circuit Breaker Quick Test', 'BLUE')}")
    print("=" * 60)
    
    # Check server
    if not check_server():
        print(f"{colored('❌ Server is not running!', 'RED')}")
        return
    print(f"{colored('✅ Server is running', 'GREEN')}")
    
    # Reset
    reset_circuit()
    print(f"{colored('✅ Reset complete', 'GREEN')}")
    
    # Quick tests
    test_closed_state()
    test_trip_circuit()
    test_open_state()
    
    print(f"\n{colored('⏭️  Skipping HALF_OPEN test (use --full for complete test)', 'YELLOW')}")
    
    # Metrics
    metrics = get_metrics()
    print_metrics(metrics)
    
    # Reset
    reset_circuit()
    print(f"\n{colored('✅ Quick Test Complete!', 'GREEN')}")


def interactive_mode() -> None:
    """Interactive testing mode."""
    print(f"{colored('🎮 Interactive Circuit Breaker Tester', 'BLUE')}")
    print("=" * 60)
    
    if not check_server():
        print(f"{colored('❌ Server is not running!', 'RED')}")
        return
    
    while True:
        print(f"\n{colored('Options:', 'CYAN')}")
        print("  1. Send custom request")
        print("  2. Trip circuit (3 failures)")
        print("  3. View metrics")
        print("  4. View current state")
        print("  5. Reset circuit")
        print("  6. Run full test")
        print("  7. Exit")
        
        choice = input(f"\n{colored('Enter choice (1-7): ', 'YELLOW')}")
        
        if choice == '1':
            prompt = input("Enter prompt: ")
            response = send_request(prompt)
            print_response(response, verbose=True)
        
        elif choice == '2':
            test_trip_circuit()
        
        elif choice == '3':
            metrics = get_metrics()
            print_metrics(metrics)
        
        elif choice == '4':
            state = get_state()
            state_color = {
                'CLOSED': 'GREEN',
                'OPEN': 'RED',
                'HALF_OPEN': 'YELLOW'
            }.get(state, 'NC')
            print(f"Current State: {colored(state, state_color)}")
        
        elif choice == '5':
            reset_circuit()
            print(f"{colored('✅ Circuit reset', 'GREEN')}")
        
        elif choice == '6':
            run_full_test()
            break
        
        elif choice == '7':
            print("Goodbye!")
            break
        
        else:
            print(f"{colored('Invalid choice', 'RED')}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--quick":
            run_quick_test()
        elif sys.argv[1] == "--interactive" or sys.argv[1] == "-i":
            interactive_mode()
        elif sys.argv[1] == "--help" or sys.argv[1] == "-h":
            print("Circuit Breaker Test Script")
            print("\nUsage:")
            print("  python test_circuit.py              # Full test suite")
            print("  python test_circuit.py --quick      # Quick test (no wait)")
            print("  python test_circuit.py --interactive # Interactive mode")
            print("  python test_circuit.py --help       # Show this help")
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Use --help for usage information")
    else:
        run_full_test()

