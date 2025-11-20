"""Fallback Agent - Handles fallback model calls when primary fails."""
import time
import google.generativeai as genai
from datetime import datetime

from core.models import AgentLog, AgentType, AgentRequest, ModelResponse
from config import get_settings


class FallbackAgent:
    """
    Fallback Agent provides backup model responses.
    
    Responsibilities:
    - Call fallback model when primary fails
    - Provide degraded but functional service
    - Track fallback usage
    - Attempt recovery strategies
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.logs = []
        
        # Configure fallback model (lighter/faster model)
        genai.configure(api_key=self.settings.gemini_api_key)
        
        # Use fallback model from environment variable or default
        self.model_name = self.settings.fallback_model
        print(f"[DEBUG] Configuring fallback model: {self.model_name}")
        
        self.fallback_model = genai.GenerativeModel(self.model_name)
        
        self._log("INFO", f"Fallback Agent initialized with model: {self.model_name}")
    
    def get_fallback_response(self, request: AgentRequest) -> ModelResponse:
        """
        Get a response from the fallback model.
        
        Args:
            request: The user's request
            
        Returns:
            ModelResponse from fallback model
        """
        self._log("WARNING", "Activating fallback model")
        
        start_time = time.time()
        
        try:
            # Prepare the prompt with fallback context
            full_prompt = request.prompt
            if request.context:
                full_prompt = f"Context: {request.context}\n\nPrompt: {request.prompt}"
            
            # Add a system note about degraded mode (optional)
            # full_prompt = f"[FALLBACK MODE] {full_prompt}"
            
            # Call fallback model with safety settings
            safety_settings = [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"}
            ]
            
            response = self.fallback_model.generate_content(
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
            
            # Fallback model typically has lower confidence
            confidence = 0.7
            
            self._log("INFO", f"Fallback model responded in {latency:.0f}ms")
            
            return ModelResponse(
                text=response_text,
                model_name=f"{self.model_name} (fallback)",
                latency_ms=round(latency, 2),
                confidence=confidence
            )
            
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            self._log("ERROR", f"Fallback model failed after {latency:.0f}ms: {str(e)}")
            
            # Last resort: return a generic error message
            return ModelResponse(
                text="I apologize, but I'm experiencing technical difficulties and cannot process your request at this time. Please try again later.",
                model_name="error_handler",
                latency_ms=round(latency, 2),
                confidence=0.0
            )
    
    def _log(self, level: str, message: str):
        """Add a log entry."""
        log = AgentLog(
            timestamp=datetime.now(),
            agent_type=AgentType.FALLBACK,
            message=message,
            level=level
        )
        self.logs.append(log)

