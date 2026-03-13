"""Configuration helpers for WhatsApp integration"""

from pathlib import Path
import json


def create_whatsapp_config(
    phone_number: str,
    api_key: str,
    provider: str = "openrouter",
    model: str = "anthropic/claude-opus-4-5"
) -> dict:
    """Create a WhatsApp-enabled NanoBot config"""
    return {
        "providers": {
            provider: {
                "apiKey": api_key
            }
        },
        "agents": {
            "defaults": {
                "model": model,
                "provider": provider
            }
        },
        "channels": {
            "whatsapp": {
                "enabled": True,
                "allowFrom": [phone_number]
            }
        }
    }


def save_config(config: dict, config_path: Path | None = None) -> Path:
    """Save config to file"""
    if config_path is None:
        config_path = Path.home() / ".nanobot" / "config.json"
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    return config_path
