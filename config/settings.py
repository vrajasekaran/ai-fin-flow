"""
Configuration settings for FinFlow AI Agents.

This module provides centralized configuration management using Pydantic settings.
All environment variables are automatically loaded and validated.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Attributes:
        openai_api_key: OpenAI API key for LLM interactions
        openai_model: OpenAI model to use for agents
        anthropic_api_key: Anthropic API key (alternative LLM)
        anthropic_model: Anthropic model to use
        yahoo_finance_api_key: Yahoo Finance API key
        alpha_vantage_api_key: Alpha Vantage API key
        fred_api_key: FRED API key
        aws_access_key_id: AWS access key
        aws_secret_access_key: AWS secret key
        aws_region: AWS region
        aws_s3_bucket: S3 bucket for data storage
        database_url: Database connection URL
        chroma_persist_directory: ChromaDB persistence directory
        redis_url: Redis connection URL
        mlflow_tracking_uri: MLflow tracking server URI
        mlflow_experiment_name: MLflow experiment name
        secret_key: JWT secret key
        algorithm: JWT algorithm
        access_token_expire_minutes: JWT token expiration time
        log_level: Logging level
        log_file: Log file path
        max_agent_retries: Maximum retries for agent operations
        agent_timeout: Agent operation timeout in seconds
        batch_size: Batch size for data processing
        huggingface_hub_token: Hugging Face Hub token
        model_cache_dir: Directory for model caching
        enable_opentelemetry: Enable OpenTelemetry monitoring
        otel_endpoint: OpenTelemetry endpoint
    """
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., description="OpenAI API key")
    openai_model: str = Field(default="gpt-4-turbo-preview", description="OpenAI model")
    
    # Anthropic Configuration (Alternative LLM)
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229", description="Anthropic model")
    
    # Financial Data APIs
    yahoo_finance_api_key: Optional[str] = Field(None, description="Yahoo Finance API key")
    alpha_vantage_api_key: str = Field(..., description="Alpha Vantage API key")
    fred_api_key: str = Field(..., description="FRED API key")
    
    # AWS Configuration
    aws_access_key_id: Optional[str] = Field(None, description="AWS access key ID")
    aws_secret_access_key: Optional[str] = Field(None, description="AWS secret access key")
    aws_region: str = Field(default="us-east-1", description="AWS region")
    aws_s3_bucket: str = Field(default="finance-gpt-agents-data", description="S3 bucket name")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./data/finance_gpt.db", description="Database URL")
    chroma_persist_directory: str = Field(default="./data/chroma", description="ChromaDB persistence directory")
    redis_url: str = Field(default="redis://localhost:6379", description="Redis URL")
    
    # MLflow Configuration
    mlflow_tracking_uri: str = Field(default="http://localhost:5000", description="MLflow tracking URI")
    mlflow_experiment_name: str = Field(default="finance-gpt-agents", description="MLflow experiment name")
    
    # Security Configuration
    secret_key: str = Field(..., description="JWT secret key")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="JWT token expiration minutes")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="./logs/finance_gpt.log", description="Log file path")
    
    # Agent Configuration
    max_agent_retries: int = Field(default=3, description="Maximum agent retries")
    agent_timeout: int = Field(default=300, description="Agent timeout in seconds")
    batch_size: int = Field(default=10, description="Batch size for processing")
    
    # Hugging Face Configuration
    huggingface_hub_token: Optional[str] = Field(None, description="Hugging Face Hub token")
    model_cache_dir: str = Field(default="./models", description="Model cache directory")
    
    # Monitoring Configuration
    enable_opentelemetry: bool = Field(default=True, description="Enable OpenTelemetry")
    otel_endpoint: str = Field(default="http://localhost:4317", description="OpenTelemetry endpoint")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Get the global settings instance.
    
    Returns:
        Settings: The application settings
    """
    return settings


def validate_settings() -> bool:
    """
    Validate that all required settings are properly configured.
    
    Returns:
        bool: True if settings are valid, False otherwise
    """
    try:
        # Test required settings
        required_settings = [
            settings.openai_api_key,
            settings.alpha_vantage_api_key,
            settings.fred_api_key,
            settings.secret_key,
        ]
        
        # Check if any required setting is missing
        if any(not setting for setting in required_settings):
            return False
            
        return True
    except Exception:
        return False


# Export settings for easy access
__all__ = ["Settings", "settings", "get_settings", "validate_settings"] 