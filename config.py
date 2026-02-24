"""Configuration module for the Mistral Voice Business Agent."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    """Immutable configuration container."""

    livekit_url: str
    livekit_api_key: str
    livekit_api_secret: str
    mistral_api_key: str
    stt_provider: str = "deepgram"
    tts_provider: str = "cartesia"


def get_config() -> Config:
    """Load and return configuration from environment variables."""
    required_vars = [
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET",
        "MISTRAL_API_KEY",
    ]

    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"Missing required environment variable: {var}")

    return Config(
        livekit_url=os.getenv("LIVEKIT_URL", ""),
        livekit_api_key=os.getenv("LIVEKIT_API_KEY", ""),
        livekit_api_secret=os.getenv("LIVEKIT_API_SECRET", ""),
        mistral_api_key=os.getenv("MISTRAL_API_KEY", ""),
        stt_provider=os.getenv("STT_PROVIDER", "deepgram"),
        tts_provider=os.getenv("TTS_PROVIDER", "cartesia"),
    )
