"""
SNS Auto Poster - エントリーポイント

使い方:
  python main.py            # スケジューラー起動（通常運用）
  python main.py --generate # 今日分の投稿を今すぐ生成
  python main.py --post-now # 生成済みの未投稿分を今すぐ全投稿
  python main.py --build-kb # PDFから知識ベースを再構築
  python main.py --preview  # 今日分の投稿内容を表示（投稿しない）
"""
import sys
from pathlib import Path


def cmd_generate():
    from config_loader import load_config
    from generator import generate_daily_posts
    from pdf_reader import build_knowledge_base

    config = load_config()
    if config.get("USE_PDF_KNOWLEDGE") == "yes":
        print("知識ベースを更新中...")
        build_knowledge_base()
    print("投稿を生成中...")
    posts = generate_daily_posts(config)
    print(f"\n完了: {len(posts)}件生成")


def cmd_post_now():
    import json
    from datetime import date
    from config_loader import load_config
    from poster import post_entry

    config = load_config()
    path = Path(__file__).parent / "posts" / f"{date.today().isoformat()}.json"
    if not path.exists():
        print("今日分の投稿ファイルが見つかりません。先に --generate を実行してください。")
        return

    with open(path, encoding="utf-8") as f:
        posts = json.load(f)

    pending = [p for p in posts if p["status"] == "pending"]
    print(f"未投稿: {len(pending)}件を投稿します...")

    for entry in pending:
        results = post_entry(entry, config)
        entry["status"] = "posted"

    with open(path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)
    print("完了")


def cmd_build_kb():
    from pdf_reader import build_knowledge_base
    print("知識ベースを再構築中...")
    build_knowledge_base(force=True)


def cmd_preview():
    import json
    from datetime import date

    path = Path(__file__).parent / "posts" / f"{date.today().isoformat()}.json"
    if not path.exists():
        print("今日分の投稿ファイルが見つかりません。")
        return

    with open(path, encoding="utf-8") as f:
        posts = json.load(f)

    for p in posts:
        print(f"\n{'='*60}")
        print(f"[{p['time']}] #{p['id']} ({p['type']}) status={p['status']}")
        if p.get("x_text"):
            print(f"\n--- X ({len(p['x_text'])}字) ---")
            print(p["x_text"])
        if p.get("threads_text"):
            print(f"\n--- Threads ({len(p['threads_text'])}字) ---")
            print(p["threads_text"])


def cmd_scheduler():
    from scheduler import run
    run()


COMMANDS = {
    "--generate": cmd_generate,
    "--post-now": cmd_post_now,
    "--build-kb": cmd_build_kb,
    "--preview":  cmd_preview,
}

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] in COMMANDS:
        COMMANDS[args[0]]()
    else:
        cmd_scheduler()
