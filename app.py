"""
AI Ops Circuit Breaker - FastAPI Application
A multi-agent system demonstrating production-ready AI reliability patterns.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from contextlib import asynccontextmanager
import json
from typing import List
from datetime import datetime

from config import get_settings
from core import CircuitBreaker, HallucinationDetector
from core.models import AgentRequest
from agents import RouterAgent, HealthMonitorAgent, FallbackAgent


# Global state
settings = get_settings()
circuit_breaker = None
router_agent = None
active_connections: List[WebSocket] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize system on startup."""
    global circuit_breaker, router_agent
    
    print("🚀 Initializing AI Ops Circuit Breaker System...")
    
    # Initialize components
    circuit_breaker = CircuitBreaker(
        failure_threshold=settings.failure_threshold,
        success_threshold=settings.success_threshold,
        timeout_seconds=settings.timeout_seconds
    )
    
    hallucination_detector = HallucinationDetector(
        confidence_threshold=settings.confidence_threshold
    )
    
    health_monitor = HealthMonitorAgent()
    fallback_agent = FallbackAgent()
    
    router_agent = RouterAgent(
        circuit_breaker=circuit_breaker,
        health_monitor=health_monitor,
        fallback_agent=fallback_agent,
        hallucination_detector=hallucination_detector
    )
    
    print("✅ System initialized successfully!")
    print(f"   Primary Model: {settings.primary_model}")
    print(f"   Fallback Model: {settings.fallback_model}")
    print(f"   Circuit Breaker: Failure threshold = {settings.failure_threshold}")
    
    yield
    
    print("🛑 Shutting down...")


app = FastAPI(
    title="AI Ops Circuit Breaker",
    description="Multi-agent system for reliable AI operations",
    version="1.0.0",
    lifespan=lifespan
)


# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main web interface."""
    with open("static/index.html", "r") as f:
        return HTMLResponse(content=f.read())


@app.post("/api/process")
async def process_request(request: AgentRequest):
    """
    Process a request through the agent system.
    
    This endpoint demonstrates the full circuit breaker pattern:
    1. Router receives request
    2. Checks circuit breaker state
    3. Calls primary model or fallback
    4. Detects hallucinations
    5. Returns response with full telemetry
    """
    try:
        response = router_agent.process_request(request)
        
        # Broadcast update to all connected WebSocket clients
        await broadcast_update({
            "type": "response",
            "data": response.model_dump()
        })
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/metrics")
async def get_metrics():
    """Get current circuit breaker metrics."""
    return circuit_breaker.get_metrics()


@app.post("/api/reset")
async def reset_circuit():
    """Reset the circuit breaker to initial state."""
    circuit_breaker.reset()
    
    await broadcast_update({
        "type": "reset",
        "message": "Circuit breaker reset"
    })
    
    return {"status": "reset", "message": "Circuit breaker has been reset"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates.
    
    Sends:
    - Agent logs in real-time
    - Circuit breaker state changes
    - Metrics updates
    """
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        # Send initial metrics
        metrics = circuit_breaker.get_metrics()
        await websocket.send_json({
            "type": "metrics",
            "data": metrics.model_dump()
        })
        
        # Keep connection alive
        while True:
            # Wait for messages from client (ping/pong)
            await websocket.receive_text()
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)


async def broadcast_update(message: dict):
    """Broadcast a message to all connected WebSocket clients."""
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except:
            # Remove dead connections
            if connection in active_connections:
                active_connections.remove(connection)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "circuit_state": circuit_breaker.state.value
    }


if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("AI Ops Circuit Breaker - Demo System")
    print("=" * 60)
    print()
    print("Starting server on http://localhost:8000")
    print("Open your browser to see the live dashboard!")
    print()
    print("Press CTRL+C to stop")
    print("=" * 60)
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

