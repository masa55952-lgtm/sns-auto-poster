"""Claude APIを使って投稿文を生成するモジュール"""
import json
import random
from pathlib import Path

import anthropic

from config_loader import load_config, get_hashtags, get_topics
from pdf_reader import get_random_chunks

POSTS_DIR = Path(__file__).parent / "posts"


POST_TYPES = ["quote", "insight", "tip", "question"]

X_SYSTEM_TMPL = """\
あなたは {name} というSNSアカウントの投稿文ライターです。
プロフィール: {profile}
口調: {tone}
絵文字: {emoji}
必ず{max_chars}文字以内で書くこと。改行は最小限に。ハッシュタグは末尾に{hashtag_instruction}。
投稿文だけを出力すること（説明・前置き不要）。\
"""

THREADS_SYSTEM_TMPL = """\
あなたは {name} というSNSアカウントの投稿文ライターです。
プロフィール: {profile}
口調: {tone}
絵文字: {emoji}
最大{max_chars}文字で、X版より詳しく・深みのある内容を書く。
ハッシュタグは末尾に{hashtag_instruction}。
投稿文だけを出力すること（説明・前置き不要）。\
"""

TYPE_PROMPTS = {
    "quote": "以下の本の一節を引用し、あなた自身の気づきや解釈を加えた投稿を書いてください。\n\n引用元: {book}\n一節: {chunk}",
    "insight": "テーマ「{topic}」について、あなたが最近気づいたことや考察を投稿してください。",
    "tip": "テーマ「{topic}」に関する、すぐに実践できる具体的なTipを1つ投稿してください。",
    "question": "テーマ「{topic}」についてフォロワーに問いかける投稿を書いてください。",
}


def _build_system(config: dict, platform: str) -> str:
    hashtags = get_hashtags(config)
    hashtag_instruction = f"{' '.join(hashtags[:3])} を付ける" if config.get("USE_HASHTAG") == "yes" else "付けない"
    emoji = "積極的に使う" if config.get("USE_EMOJI") == "yes" else "使わない"
    tmpl = X_SYSTEM_TMPL if platform == "x" else THREADS_SYSTEM_TMPL
    max_chars = config.get("X_MAX_CHARS", "140") if platform == "x" else config.get("THREADS_MAX_CHARS", "500")
    return tmpl.format(
        name=config.get("CHARACTER_NAME", ""),
        profile=config.get("CHARACTER_PROFILE", ""),
        tone=config.get("TONE", "casual"),
        emoji=emoji,
        max_chars=max_chars,
        hashtag_instruction=hashtag_instruction,
    )


def _pick_post_type(config: dict) -> str:
    weights = {
        "quote":    int(config.get("TYPE_QUOTE",    30)),
        "insight":  int(config.get("TYPE_INSIGHT",  30)),
        "tip":      int(config.get("TYPE_TIP",      25)),
        "question": int(config.get("TYPE_QUESTION", 15)),
    }
    types = list(weights.keys())
    w = list(weights.values())
    return random.choices(types, weights=w, k=1)[0]


def _build_user_prompt(post_type: str, config: dict) -> str:
    topics = get_topics(config)
    topic = random.choice(topics) if topics else "自己成長"

    if post_type == "quote":
        chunks = get_random_chunks(1)
        if chunks:
            return TYPE_PROMPTS["quote"].format(book=chunks[0]["book"], chunk=chunks[0]["text"])
        post_type = "insight"

    return TYPE_PROMPTS[post_type].format(topic=topic)


def generate_one_post(config: dict, platform: str, post_type: str | None = None) -> str:
    client = anthropic.Anthropic(api_key=config["ANTHROPIC_API_KEY"])
    if post_type is None:
        post_type = _pick_post_type(config)

    system = _build_system(config, platform)
    user_prompt = _build_user_prompt(post_type, config)

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text.strip()


def generate_daily_posts(config: dict) -> list[dict]:
    """1日分の投稿を生成してJSONに保存する"""
    from datetime import date

    n = int(config.get("POSTS_PER_DAY", 10))
    times = [t.strip() for t in config.get("POST_TIMES", "").split(",") if t.strip()]
    post_to = config.get("POST_TO", "both")
    today = date.today().isoformat()

    posts = []
    for i in range(n):
        post_time = times[i] if i < len(times) else "12:00"
        post_type = _pick_post_type(config)

        entry = {
            "id": f"{today}_{i+1:02d}",
            "date": today,
            "time": post_time,
            "type": post_type,
            "status": "pending",
            "x_text": None,
            "threads_text": None,
        }

        if post_to in ("x", "both"):
            print(f"  [{i+1}/{n}] X用テキスト生成中 ({post_type})...")
            entry["x_text"] = generate_one_post(config, "x", post_type)

        if post_to in ("threads", "both"):
            print(f"  [{i+1}/{n}] Threads用テキスト生成中 ({post_type})...")
            entry["threads_text"] = generate_one_post(config, "threads", post_type)

        posts.append(entry)

    POSTS_DIR.mkdir(exist_ok=True)
    out_path = POSTS_DIR / f"{today}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

    print(f"\n{n}件の投稿を生成しました: {out_path}")
    return posts
