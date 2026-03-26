"""Application Settings and Configuration"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = "AgriHelper SMS"
    debug: bool = False
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # SMS Gateway Configuration
    sms_gateway: str = "africas_talking"  # africas_talking, twilio, mock, or auto
    sms_mode: str = "mock"  # test mode: mock, live
    
    # Africa's Talking (FREE!) - Recommended for Africa
    africas_talking_api_key: Optional[str] = None
    africas_talking_username: Optional[str] = None
    
    # Twilio (Optional - Paid)
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None
    
    # OpenAI (Optional - Will use Ollama if not set)
    openai_api_key: Optional[str] = "sk-test-placeholder"
    
    # Weather API (Not needed - Using Free Open-Meteo)
    openweather_api_key: Optional[str] = None
    
    # Database
    database_url: str = "sqlite:///./agrihelper.db"
    
    # Webhook
    webhook_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
