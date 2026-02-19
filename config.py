"""
Configuration module for Email Automation system.
Handles Azure OpenAI API settings and application configuration.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class AzureOpenAIConfig:
    """Azure OpenAI configuration settings."""
    api_key: str
    endpoint: str
    deployment_name: str
    api_version: str = "2024-02-15-preview"
    max_tokens: int = 1000
    temperature: float = 0.7
    
    @classmethod
    def from_env(cls) -> 'AzureOpenAIConfig':
        """Load configuration from environment variables."""
        api_key = os.getenv('AZURE_OPENAI_API_KEY')
        endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        deployment_name = os.getenv('AZURE_DEPLOYMENT_NAME')
        
        if not all([api_key, endpoint, deployment_name]):
            raise ValueError(
                "Missing required environment variables. Please set: "
                "AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_DEPLOYMENT_NAME"
            )
        
        return cls(
            api_key=api_key,
            endpoint=endpoint,
            deployment_name=deployment_name
        )


@dataclass
class EmailConfig:
    """Email generation configuration."""
    max_subject_length: int = 100
    max_body_length: int = 5000
    allowed_formats: list = None
    
    def __post_init__(self):
        if self.allowed_formats is None:
            self.allowed_formats = ['plain', 'html', 'markdown']


# Global configuration instance
_config: Optional[AzureOpenAIConfig] = None


def get_config() -> AzureOpenAIConfig:
    """Get or create the global configuration instance."""
    global _config
    if _config is None:
        _config = AzureOpenAIConfig.from_env()
    return _config


def set_config(config: AzureOpenAIConfig):
    """Set the global configuration instance."""
    global _config
    _config = config
