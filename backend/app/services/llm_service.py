"""LLM service module"""

from hello_agents import HelloAgentsLLM
from ..config import get_settings

# Global LLM instance
_llm_instance = None


def get_llm() -> HelloAgentsLLM:
    """
    Get the LLM instance (singleton)
    
    Returns:
        HelloAgentsLLM instance
    """
    global _llm_instance
    
    if _llm_instance is None:
        settings = get_settings()
        
        # HelloAgentsLLM automatically reads its configuration from environment variables,
        # including OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, etc.
        _llm_instance = HelloAgentsLLM()
        
        print(f"✅ LLM service initialized successfully")
        print(f"   Provider: {_llm_instance.provider}")
        print(f"   Model: {_llm_instance.model}")
    
    return _llm_instance


def reset_llm():
    """Reset the LLM instance (for testing or reconfiguration)"""
    global _llm_instance
    _llm_instance = None

