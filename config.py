"""Configuration module"""

import os
from dataclasses import dataclass


@dataclass
class Config:
    """Bot configuration."""

    bot_token: str
    db_path: str = "crypto_bot.db"
    coingecko_api_key: str = ""
    admin_ids: list = None

    @classmethod
    def from_env(cls):
        """Load config from environment variables."""
        return cls(
            bot_token=os.getenv("BOT_TOKEN", ""),
            db_path=os.getenv("DB_PATH", "crypto_bot.db"),
            coingecko_api_key=os.getenv("COIN_GECKO_API_KEY", ""),
            admin_ids=[int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x],
        )
