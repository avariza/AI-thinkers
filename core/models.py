"""Data models for the circuit breaker system."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class CircuitState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "CLOSED"      # Normal operation
    OPEN = "OPEN"          # Failing, using fallback
    HALF_OPEN = "HALF_OPEN"  # Testing if primary recovered


class AgentType(str, Enum):
    """Types of agents in the system."""
    ROUTER = "ROUTER"
    HEALTH_MONITOR = "HEALTH_MONITOR"
    FALLBACK = "FALLBACK"


class AgentLog(BaseModel):
    """Log entry from an agent."""
    timestamp: datetime = Field(default_factory=datetime.now)
    agent_type: AgentType
    message: str
    level: str = "INFO"  # INFO, WARNING, ERROR
    metadata: Optional[Dict[str, Any]] = None


class HallucinationScore(BaseModel):
    """Score indicating likelihood of hallucination."""
    confidence: float = Field(ge=0.0, le=1.0, description="Model confidence")
    consistency_score: float = Field(ge=0.0, le=1.0, description="Internal consistency")
    overall_score: float = Field(ge=0.0, le=1.0, description="Combined score")
    is_hallucination: bool
    reasoning: str


class ModelResponse(BaseModel):
    """Response from an AI model."""
    text: str
    model_name: str
    tokens_used: Optional[int] = None
    latency_ms: float
    confidence: Optional[float] = None


class AgentRequest(BaseModel):
    """Request to the agent system."""
    prompt: str
    context: Optional[str] = None
    user_id: Optional[str] = "demo_user"


class AgentResponse(BaseModel):
    """Response from the agent system."""
    request_id: str
    response_text: str
    model_used: str
    circuit_state: CircuitState
    hallucination_score: HallucinationScore
    agent_logs: List[AgentLog]
    total_latency_ms: float
    fallback_triggered: bool


class CircuitBreakerMetrics(BaseModel):
    """Metrics for the circuit breaker."""
    state: CircuitState
    failure_count: int
    success_count: int
    total_requests: int
    hallucinations_detected: int
    fallback_activations: int
    avg_latency_ms: float
    uptime_percentage: float

