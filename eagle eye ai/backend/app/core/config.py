"""
AI Eagle Eye - Optimized Configuration
Lightweight, fast, with AI guardrails
"""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """AI Eagle Eye Settings - Optimized"""

    # Application
    app_name: str = "AI Eagle Eye"
    app_version: str = "1.0.0"
    debug: bool = False

    # AI Provider: "ollama" or "huggingface"
    ai_provider: str = "ollama"

    # Ollama (local, fast, private)
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llava"  # llava for vision, llama3 for text

    # Hugging Face (cloud, powerful)
    hf_api_key: str = ""
    hf_model: str = "microsoft/Florence-2-base"  # Vision model

    # Guardrails
    enable_guardrails: bool = True
    min_confidence: float = 0.5  # Reject low confidence detections
    max_alerts_per_hour: int = 20  # Prevent spam

    # Storage (optimized)
    storage_path: Path = Field(default=Path("./storage"))
    max_storage_gb: float = 30.0  # Reduced default
    video_retention_days: int = 5  # Reduced default
    enable_circular_recording: bool = True

    # Video (lightweight)
    default_fps: int = 20  # Reduced from 24
    default_resolution: str = "1280x720"  # HD instead of Full HD
    segment_duration_minutes: int = 10

    # Detection
    enable_license_plate: bool = True
    enable_face: bool = True
    enable_motion: bool = True
    motion_threshold: int = 30  # Less sensitive = fewer false positives

    # Camera
    max_cameras: int = 4  # Reduced from 8

    # Email
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    email_from: str = ""
    email_to: str = ""
    enable_email_alerts: bool = False

    # SMS
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone: str = ""
    escalation_phone: str = ""
    enable_sms_escalation: bool = False
    escalation_threshold_minutes: int = 30

    # Threat tracking
    threat_window_minutes: int = 10
    repeat_match_window_minutes: int = 30

    # Compliance
    recording_notice: str = "⚠️ AI Eagle Eye - Video surveillance in progress"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()


def get_settings() -> Settings:
    """Get settings instance"""
    return settings
