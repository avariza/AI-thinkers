"""Health Monitor Agent - Monitors model health and makes calls to primary model."""
import time
import google.generativeai as genai
from typing import Optional
from datetime import datetime

from core.models import AgentLog, AgentType, AgentRequest, ModelResponse
from config import get_settings


class HealthMonitorAgent:
    """
    Health Monitor Agent manages primary model calls and health checks.
    
    Responsibilities:
    - Make calls to primary model (Gemini)
    - Monitor response quality
    - Track latency and performance
    - Report health metrics
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.logs = []
        
        # Configure Gemini
        genai.configure(api_key=self.settings.gemini_api_key)
        
        # Use primary model from environment variable or default
        self.model_name = self.settings.primary_model
        print(f"[DEBUG] Configuring primary model: {self.model_name}")
        
        self.primary_model = genai.GenerativeModel(self.model_name)
        
        self._log("INFO", f"Health Monitor initialized with model: {self.model_name}")
    
    def call_primary_model(self, request: AgentRequest) -> ModelResponse:
        """
        Call the primary AI model (Gemini).
        
        Args:
            request: The user's request
            
        Returns:
            ModelResponse with the model's output
            
        Raises:
            Exception: If the model call fails
        """
        self._log("INFO", "Calling primary model...")
        
        start_time = time.time()
        
        try:
            # Prepare the prompt
            full_prompt = request.prompt
            if request.context:
                full_prompt = f"Context: {request.context}\n\nPrompt: {request.prompt}"
            
            # Call Gemini with safety settings
            safety_settings = [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"}
            ]
            
            response = self.primary_model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.settings.temperature,
                    max_output_tokens=2048,  # Increased from 500 to avoid truncation
                ),
                safety_settings=safety_settings
            )
            
            latency = (time.time() - start_time) * 1000
            
            # Extract response text safely with detailed debugging
            try:
                response_text = response.text
            except ValueError as e:
                # Debug: inspect the response structure
                finish_reason = None
                safety_ratings_info = "No safety ratings"
                
                if hasattr(response, 'candidates') and response.candidates:
                    candidate = response.candidates[0]
                    finish_reason = candidate.finish_reason if hasattr(candidate, 'finish_reason') else None
                    
                    # Check safety ratings (try both candidate and response level)
                    safety_ratings = None
                    if hasattr(candidate, 'safety_ratings') and candidate.safety_ratings:
                        safety_ratings = candidate.safety_ratings
                    elif hasattr(response, 'safety_ratings') and response.safety_ratings:
                        safety_ratings = response.safety_ratings
                    
                    if safety_ratings:
                        safety_ratings_info = ", ".join([
                            f"{rating.category.name}: {rating.probability.name}"
                            for rating in safety_ratings
                        ])
                
                # Log detailed error information
                error_details = f"Finish reason: {finish_reason}, Safety: {safety_ratings_info}"
                self._log("ERROR", f"Response extraction failed. {error_details}")
                
                # Try to extract partial text from parts
                if hasattr(response, 'candidates') and response.candidates:
                    candidate = response.candidates[0]
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        parts = candidate.content.parts
                        if parts and len(parts) > 0:
                            try:
                                partial_text = ''.join([p.text for p in parts if hasattr(p, 'text')])
                                if partial_text:
                                    self._log("WARNING", "Retrieved partial response from parts")
                                    response_text = partial_text
                                else:
                                    raise Exception(f"Empty response. {error_details}")
                            except:
                                raise Exception(f"Cannot extract text from parts. {error_details}")
                        else:
                            raise Exception(f"No parts in response. {error_details}")
                    else:
                        raise Exception(f"No content in candidate. {error_details}")
                else:
                    raise Exception(f"No candidates in response. {error_details}")
            
            # Try to get safety ratings as confidence proxy
            confidence = self._estimate_confidence(response)
            
            self._log("INFO", f"Primary model responded in {latency:.0f}ms")
            
            return ModelResponse(
                text=response_text,
                model_name=self.model_name,
                latency_ms=round(latency, 2),
                confidence=confidence
            )
            
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            self._log("ERROR", f"Primary model failed after {latency:.0f}ms: {str(e)}")
            raise e
    
    def _estimate_confidence(self, response) -> float:
        """
        Estimate confidence from response metadata.
        
        Args:
            response: The model response object
            
        Returns:
            Confidence score between 0 and 1
        """
        try:
            # Check if response has safety ratings
            if hasattr(response, 'safety_ratings') and response.safety_ratings:
                # Convert safety ratings to confidence
                # Lower risk = higher confidence
                avg_safety = sum(
                    1.0 if rating.probability.name == 'NEGLIGIBLE' else 
                    0.8 if rating.probability.name == 'LOW' else
                    0.5 if rating.probability.name == 'MEDIUM' else 0.2
                    for rating in response.safety_ratings
                ) / len(response.safety_ratings)
                return avg_safety
            
            # Default confidence if no metadata available
            return 0.75
            
        except Exception:
            return 0.75
    
    def check_health(self) -> dict:
        """
        Perform a health check on the primary model.
        
        Returns:
            Health status dictionary
        """
        try:
            test_request = AgentRequest(prompt="Respond with 'OK' if you are operational.")
            response = self.call_primary_model(test_request)
            
            return {
                "status": "healthy",
                "latency_ms": response.latency_ms,
                "model": self.model_name
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "model": self.model_name
            }
    
    def _log(self, level: str, message: str):
        """Add a log entry."""
        log = AgentLog(
            timestamp=datetime.now(),
            agent_type=AgentType.HEALTH_MONITOR,
            message=message,
            level=level
        )
        self.logs.append(log)

