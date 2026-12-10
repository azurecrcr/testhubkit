"""开源版视觉模型配置（不依赖 OmniFlow 私有模块 core.config.omniflow）。

全站 / 个人视觉模型 URL、Key、Model 从环境变量或 MySQL builtin_ai_config 读取。
"""

from __future__ import annotations

import os
from typing import Any

_DEFAULT_VISION_MODEL = "gpt-4o"


def is_omniflow_vision_configured(cfg: dict[str, Any] | None) -> bool:
    if not cfg:
        return False
    base_url = str(cfg.get("vision_api_base_url") or "").strip().rstrip("/")
    api_key = str(cfg.get("vision_api_key") or "").strip()
    model = str(cfg.get("vision_model") or "").strip()
    return bool(base_url and api_key and model)


def with_auto_locator_vision_fallback(cfg: dict[str, Any]) -> dict[str, Any]:
    out = dict(cfg)
    out["locator_vision_fallback"] = is_omniflow_vision_configured(out)
    return out


def get_env_omniflow_vision_config() -> dict[str, Any]:
    base = os.environ.get("VISION_API_BASE_URL", "").strip().rstrip("/")
    if not base:
        base = os.environ.get("BUILTIN_AI_BASE_URL", "").strip().rstrip("/")
    key = os.environ.get("VISION_API_KEY", "").strip()
    if not key:
        key = os.environ.get("BUILTIN_AI_API_KEY", "").strip()
    model = (
        os.environ.get("VISION_MODEL", _DEFAULT_VISION_MODEL).strip()
        or _DEFAULT_VISION_MODEL
    )
    return with_auto_locator_vision_fallback(
        {
            "vision_api_base_url": base,
            "vision_api_key": key,
            "vision_model": model,
            "source": "env",
        }
    )


def get_omniflow_vision_config() -> dict[str, Any]:
    try:
        from core.services.ai.builtin_ai_config_db import get_stored_omniflow_vision_config

        stored = get_stored_omniflow_vision_config()
        if stored and is_omniflow_vision_configured(stored):
            return stored
        if stored:
            env_cfg = get_env_omniflow_vision_config()
            if is_omniflow_vision_configured(env_cfg):
                return env_cfg
            return stored
    except Exception:
        pass
    return get_env_omniflow_vision_config()


def sync_omniflow_vision_env(vision_cfg: dict[str, Any]) -> None:
    """开源版不写 OmniFlow .env，跳过。"""
    return


def omniflow_vision_docker_env_args() -> list[str]:
    cfg = get_omniflow_vision_config()
    mapping = {
        "VISION_API_BASE_URL": cfg.get("vision_api_base_url") or "",
        "VISION_API_KEY": cfg.get("vision_api_key") or "",
        "VISION_MODEL": cfg.get("vision_model") or _DEFAULT_VISION_MODEL,
        "LOCATOR_VISION_FALLBACK": "true"
        if cfg.get("locator_vision_fallback")
        else "false",
    }
    args: list[str] = []
    for key, val in mapping.items():
        if val is None:
            continue
        args.extend(["-e", f"{key}={val}"])
    return args
