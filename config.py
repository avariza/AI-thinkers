"""Configuration settings for the AI Ops Circuit Breaker system."""
import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    gemini_api_key: str
    
    # Circuit Breaker Settings
    # DEMO MODE: Set to 1 for immediate circuit open on first failure/fallback
    # PRODUCTION: Increase to 3-5 for more tolerance before opening circuit
    failure_threshold: int = 1  # Number of failures before opening circuit (default: 3)
    
    # HALF-OPEN RECOVERY: Number of consecutive successes needed to close circuit
    # Increase this (e.g., 3-5) to be more cautious about recovery
    success_threshold: int = 2  # Successes needed to close circuit (default: 2)
    
    # TIMEOUT: Seconds to wait before attempting half-open state after circuit opens
    # Increase this (e.g., 60-300) to wait longer before retrying primary model
    timeout_seconds: int = 10   # Time before trying half-open state (default: 30)
    
    # Hallucination Detection Settings
    confidence_threshold: float = 0.6  # Below this = potential hallucination
    consistency_check_enabled: bool = True
    
    # Model Settings (must be set via GEMINI_PRIMARY_MODEL and GEMINI_FALLBACK_MODEL env vars)
    primary_model: str = Field(validation_alias="GEMINI_PRIMARY_MODEL")
    fallback_model: str = Field(validation_alias="GEMINI_FALLBACK_MODEL")
    temperature: float = 1.0#0.7
    max_tokens: int = 500
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()

