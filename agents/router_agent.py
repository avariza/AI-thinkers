"""Router Agent - Orchestrates requests and coordinates other agents."""
import time
import uuid
from typing import Optional
from datetime import datetime

from core.models import (
    AgentLog, AgentType, AgentRequest, AgentResponse,
    CircuitState, ModelResponse
)
from core.circuit_breaker import CircuitBreaker
from core.hallucination_detector import HallucinationDetector
from agents.health_monitor_agent import HealthMonitorAgent
from agents.fallback_agent import FallbackAgent


class RouterAgent:
    """
    Router Agent coordinates all requests through the system.
    
    Responsibilities:
    - Receives incoming requests
    - Checks circuit breaker state
    - Routes to appropriate model
    - Coordinates with Health Monitor
    - Triggers Fallback when needed
    - Aggregates logs and metrics
    """
    
    def __init__(
        self,
        circuit_breaker: CircuitBreaker,
        health_monitor: HealthMonitorAgent,
        fallback_agent: FallbackAgent,
        hallucination_detector: HallucinationDetector
    ):
        self.circuit_breaker = circuit_breaker
        self.health_monitor = health_monitor
        self.fallback_agent = fallback_agent
        self.hallucination_detector = hallucination_detector
        self.logs = []
    
    def process_request(self, request: AgentRequest) -> AgentResponse:
        """
        Process an incoming request through the agent system.
        
        Args:
            request: The user's request
            
        Returns:
            AgentResponse with results and metadata
        """
        request_id = str(uuid.uuid4())
        start_time = time.time()
        self.logs = []  # Reset logs for this request
        
        self._log("INFO", f"Processing request: {request.prompt[:50]}...")
        
        fallback_triggered = False
        model_response: Optional[ModelResponse] = None
        
        try:
            # Try primary model first
            circuit_state = self.circuit_breaker.state
            self._log("INFO", f"Circuit breaker state: {circuit_state}")
            
            if circuit_state == CircuitState.OPEN:
                # Circuit is open, go straight to fallback
                self._log("WARNING", "Circuit OPEN - using fallback immediately")
                model_response = self.fallback_agent.get_fallback_response(request)
                fallback_triggered = True
            else:
                # Try primary model
                self._log("INFO", "Attempting primary model call")
                
                try:
                    model_response = self.circuit_breaker.call(
                        self.health_monitor.call_primary_model,
                        request
                    )
                    self._log("INFO", f"Primary model succeeded ({model_response.latency_ms:.0f}ms)")
                    
                except Exception as e:
                    self._log("ERROR", f"Primary model failed: {str(e)}")
                    model_response = self.fallback_agent.get_fallback_response(request)
                    fallback_triggered = True
                    self.circuit_breaker.record_fallback()
            
            # Analyze response for hallucinations
            self._log("INFO", "Running hallucination detection")
            hallucination_score = self.hallucination_detector.detect(
                response_text=model_response.text,
                prompt=request.prompt,
                model_confidence=model_response.confidence,
                metadata={'model_name': model_response.model_name}
            )
            
            if hallucination_score.is_hallucination:
                self._log(
                    "WARNING",
                    f"Hallucination detected! Score: {hallucination_score.overall_score:.2f}"
                )
                self.circuit_breaker.record_hallucination()
                
                # If we haven't used fallback yet, try it now
                if not fallback_triggered:
                    self._log("INFO", "Attempting fallback due to hallucination")
                    model_response = self.fallback_agent.get_fallback_response(request)
                    fallback_triggered = True
                    
                    # Re-check the fallback response
                    hallucination_score = self.hallucination_detector.detect(
                        response_text=model_response.text,
                        prompt=request.prompt,
                        model_confidence=model_response.confidence,
                        metadata={'model_name': model_response.model_name}
                    )
            else:
                self._log("INFO", f"Response validated (score: {hallucination_score.overall_score:.2f})")
            
            # Calculate total latency
            total_latency = (time.time() - start_time) * 1000
            
            self._log("INFO", f"Request completed successfully in {total_latency:.0f}ms")
            
            return AgentResponse(
                request_id=request_id,
                response_text=model_response.text,
                model_used=model_response.model_name,
                circuit_state=self.circuit_breaker.state,
                hallucination_score=hallucination_score,
                agent_logs=self.logs.copy(),
                total_latency_ms=round(total_latency, 2),
                fallback_triggered=fallback_triggered
            )
            
        except Exception as e:
            self._log("ERROR", f"Fatal error: {str(e)}")
            total_latency = (time.time() - start_time) * 1000
            
            # Return error response
            from core.models import HallucinationScore
            return AgentResponse(
                request_id=request_id,
                response_text=f"Error processing request: {str(e)}",
                model_used="error",
                circuit_state=self.circuit_breaker.state,
                hallucination_score=HallucinationScore(
                    confidence=0.0,
                    consistency_score=0.0,
                    overall_score=0.0,
                    is_hallucination=True,
                    reasoning="System error occurred"
                ),
                agent_logs=self.logs.copy(),
                total_latency_ms=round(total_latency, 2),
                fallback_triggered=fallback_triggered
            )
    
    def _log(self, level: str, message: str):
        """Add a log entry."""
        log = AgentLog(
            timestamp=datetime.now(),
            agent_type=AgentType.ROUTER,
            message=message,
            level=level
        )
        self.logs.append(log)
    
    def get_metrics(self):
        """Get current system metrics."""
        return self.circuit_breaker.get_metrics()

