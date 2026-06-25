"""config.txt を読み込んで辞書で返すモジュール"""
import os
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.txt"


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            "config.txt が見つかりません。\n"
            "config_template.txt をコピーして config.txt にリネームし、各項目を埋めてください。"
        )

    config = {}
    with open(CONFIG_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                config[key.strip()] = value.strip()
    return config


def get(key: str, default=None):
    return load_config().get(key, default)


def get_post_times(config: dict) -> list[str]:
    raw = config.get("POST_TIMES", "")
    return [t.strip() for t in raw.split(",") if t.strip()]


def get_hashtags(config: dict) -> list[str]:
    raw = config.get("HASHTAGS", "")
    return [f"#{t.strip()}" for t in raw.split(",") if t.strip()]


def get_topics(config: dict) -> list[str]:
    raw = config.get("TOPICS", "")
    return [t.strip() for t in raw.split(",") if t.strip()]
