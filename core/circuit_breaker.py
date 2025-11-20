"""Circuit Breaker implementation for AI model reliability."""
import time
from datetime import datetime, timedelta
from typing import Optional
from .models import CircuitState, CircuitBreakerMetrics


class CircuitBreaker:
    """
    Circuit Breaker pattern for AI model calls.
    
    States:
    - CLOSED: Normal operation, primary model in use
    - OPEN: Too many failures, using fallback only
    - HALF_OPEN: Testing if primary model recovered
    """
    
    def __init__(
        self,
        failure_threshold: int = 3,
        success_threshold: int = 2,
        timeout_seconds: int = 30
    ):
        self.failure_threshold = failure_threshold
        self.success_threshold = success_threshold
        self.timeout_seconds = timeout_seconds
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        
        # Metrics
        self.total_requests = 0
        self.hallucinations_detected = 0
        self.fallback_activations = 0
        self.latencies = []
    
    def call(self, func, *args, **kwargs):
        """
        Execute a function through the circuit breaker.
        
        Args:
            func: Function to execute (model call)
            *args, **kwargs: Arguments to pass to the function
            
        Returns:
            Result from the function
            
        Raises:
            Exception: If circuit is OPEN or function fails
        """
        self.total_requests += 1
        
        # Check if we should transition from OPEN to HALF_OPEN
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
        
        # If circuit is OPEN, don't even try
        if self.state == CircuitState.OPEN:
            raise Exception("Circuit breaker is OPEN - using fallback")
        
        # Try to execute the function
        try:
            start_time = time.time()
            result = func(*args, **kwargs)
            latency = (time.time() - start_time) * 1000
            self.latencies.append(latency)
            
            self._on_success()
            return result
            
        except Exception as e:
            self._on_failure()
            raise e
    
    def record_hallucination(self):
        """Record that a hallucination was detected."""
        self.hallucinations_detected += 1
        self._on_failure()
    
    def record_fallback(self):
        """Record that fallback was activated due to primary failure."""
        self.fallback_activations += 1
        self._on_failure()  # Count fallback activation as a failure
    
    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitState.CLOSED
                self.success_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to try resetting."""
        if self.last_failure_time is None:
            return True
        
        elapsed = datetime.now() - self.last_failure_time
        return elapsed.total_seconds() >= self.timeout_seconds
    
    def get_metrics(self) -> CircuitBreakerMetrics:
        """Get current circuit breaker metrics."""
        avg_latency = sum(self.latencies) / len(self.latencies) if self.latencies else 0
        successful_requests = self.total_requests - self.hallucinations_detected - self.fallback_activations
        uptime = (successful_requests / self.total_requests * 100) if self.total_requests > 0 else 100
        
        return CircuitBreakerMetrics(
            state=self.state,
            failure_count=self.failure_count,
            success_count=self.success_count,
            total_requests=self.total_requests,
            hallucinations_detected=self.hallucinations_detected,
            fallback_activations=self.fallback_activations,
            avg_latency_ms=round(avg_latency, 2),
            uptime_percentage=round(uptime, 2)
        )
    
    def reset(self):
        """Reset the circuit breaker to initial state."""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None

