from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    frontend_url: str = "http://localhost:5173"
    api_port: int = 8000
    host: str = "0.0.0.0"
    debug: bool = True
    database_url: str = "sqlite:///./sunrise_ai.db"
    duplicate_window_minutes: int = 10

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""

    public_base_url: str = "http://localhost:8000"

    voice_provider: str = "elevenlabs"
    voice_agent_id: str = ""
    elevenlabs_api_key: str = ""
    vapi_api_key: str = ""
    vapi_phone_number_id: str = ""
    vapi_inbound_number: str = ""
    voice_name: str = ""
    voice_language: str = "en-IN"
    max_call_duration: int = 90
    temperature: float = 0.7
    max_response_tokens: int = 200

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()