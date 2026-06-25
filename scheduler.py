"""1日10投稿のスケジューラー（schedule ライブラリ使用）"""
import json
import logging
import time
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import schedule

from config_loader import load_config
from generator import generate_daily_posts
from pdf_reader import build_knowledge_base
from poster import post_entry

POSTS_DIR = Path(__file__).parent / "posts"
LOGS_DIR = Path(__file__).parent / "logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOGS_DIR / "scheduler.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)


def _load_today_posts() -> list[dict]:
    path = POSTS_DIR / f"{date.today().isoformat()}.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save_posts(posts: list[dict]):
    path = POSTS_DIR / f"{date.today().isoformat()}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)


def _log_result(entry: dict, results: dict):
    path = LOGS_DIR / f"{date.today().isoformat()}.log"
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"entry_id": entry["id"], "results": results}, ensure_ascii=False) + "\n")


def run_post_job(post_time: str):
    config = load_config()
    tz = ZoneInfo(config.get("TIMEZONE", "Asia/Tokyo"))
    now_time = datetime.now(tz).strftime("%H:%M")

    posts = _load_today_posts()
    target = [p for p in posts if p["time"] == post_time and p["status"] == "pending"]

    for entry in target:
        log.info(f"投稿開始: {entry['id']} ({entry['type']})")
        try:
            results = post_entry(entry, config)
            entry["status"] = "posted"
            entry["posted_at"] = now_time
            _log_result(entry, results)
        except Exception as e:
            log.error(f"投稿エラー: {entry['id']} - {e}")
            entry["status"] = "error"
            entry["error"] = str(e)

    _save_posts(posts)


def generate_job():
    log.info("翌日分の投稿を生成中...")
    config = load_config()
    if config.get("USE_PDF_KNOWLEDGE") == "yes":
        build_knowledge_base()
    generate_daily_posts(config)
    log.info("生成完了")


def setup_schedule(config: dict):
    times = [t.strip() for t in config.get("POST_TIMES", "").split(",") if t.strip()]
    for t in times:
        schedule.every().day.at(t).do(run_post_job, post_time=t)
        log.info(f"  投稿スケジュール登録: {t}")

    gen_time = config.get("GENERATE_TIME", "00:00")
    schedule.every().day.at(gen_time).do(generate_job)
    log.info(f"  生成スケジュール登録: {gen_time}")


def run():
    log.info("SNS Auto Poster 起動")
    config = load_config()
    setup_schedule(config)

    log.info("スケジューラー実行中... Ctrl+C で停止")
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    run()
