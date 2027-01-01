"""Configuration management module"""

import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
# First try to load .env from the current directory
load_dotenv()

# Then try to load the HelloAgents .env (if it exists)
helloagents_env = Path(__file__).parent.parent.parent.parent / "HelloAgents" / ".env"
if helloagents_env.exists():
    load_dotenv(helloagents_env, override=False)  # Do not override existing environment variables


class Settings(BaseSettings):
    """Application settings"""

    # Basic application settings
    app_name: str = "HelloAgents Smart Travel Assistant"
    app_version: str = "1.0.0"
    debug: bool = False

    # Server configuration
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS configuration - stored as a string and split in code
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000"

    # Amap API configuration
    amap_api_key: str = ""

    # Unsplash API configuration
    unsplash_access_key: str = ""
    unsplash_secret_key: str = ""

    # LLM configuration (read from environment variables, managed by HelloAgents)
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4"

    # Logging configuration
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables

    def get_cors_origins_list(self) -> List[str]:
        """Get the list of CORS origins"""
        return [origin.strip() for origin in self.cors_origins.split(',')]


# Create the global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the settings instance"""
    return settings


# Validate required configuration
def validate_config():
    """Validate that the configuration is complete"""
    errors = []
    warnings = []

    if not settings.amap_api_key:
        errors.append("AMAP_API_KEY is not configured")

    # HelloAgentsLLM reads LLM_API_KEY automatically, so OPENAI_API_KEY is not strictly required
    llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not llm_api_key:
        warnings.append("LLM_API_KEY or OPENAI_API_KEY is not configured; LLM features may be unavailable")

    if errors:
        error_msg = "Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
        raise ValueError(error_msg)

    if warnings:
        print("\n⚠️  Configuration warnings:")
        for w in warnings:
            print(f"  - {w}")

    return True


# Print configuration info (for debugging)
def print_config():
    """Print the current configuration (sensitive values hidden)"""
    print(f"App name: {settings.app_name}")
    print(f"Version: {settings.app_version}")
    print(f"Server: {settings.host}:{settings.port}")
    print(f"Amap API Key: {'configured' if settings.amap_api_key else 'not configured'}")

    # Check the LLM configuration
    llm_api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    llm_base_url = os.getenv("LLM_BASE_URL") or settings.openai_base_url
    llm_model = os.getenv("LLM_MODEL_ID") or settings.openai_model

    print(f"LLM API Key: {'configured' if llm_api_key else 'not configured'}")
    print(f"LLM Base URL: {llm_base_url}")
    print(f"LLM Model: {llm_model}")
    print(f"Log level: {settings.log_level}")

