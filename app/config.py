from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"


def _split_origins(raw_value: str) -> tuple[str, ...]:
    items = [item.strip() for item in raw_value.split(",")]
    return tuple(item for item in items if item)


@dataclass(frozen=True)
class Settings:
    app_name: str
    api_prefix: str
    deepseek_api_key: str
    deepseek_base_url: str
    deepseek_model: str
    request_timeout_seconds: float
    allow_origins: tuple[str, ...]


@lru_cache
def get_settings() -> Settings:
    # 优先读取项目目录下的 .env，方便本地直接启动。
    load_dotenv(ENV_PATH)

    allow_origins = _split_origins(
        os.getenv(
            "AI_GATEWAY_ALLOW_ORIGINS",
            "http://localhost,http://127.0.0.1,http://localhost:8080,http://127.0.0.1:8080",
        )
    )

    return Settings(
        app_name="医院陪诊 AI 网关",
        api_prefix="/api/v1",
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", "").strip(),
        deepseek_base_url=os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com").strip(),
        deepseek_model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip(),
        request_timeout_seconds=float(os.getenv("AI_GATEWAY_TIMEOUT_SECONDS", "60").strip()),
        allow_origins=allow_origins,
    )
