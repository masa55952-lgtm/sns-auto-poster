"""X と Threads への実際の投稿処理"""
import time
import requests
from requests_oauthlib import OAuth1


# ─── X (Twitter) ──────────────────────────────────────────

def post_to_x(text: str, config: dict) -> dict:
    url = "https://api.twitter.com/2/tweets"
    auth = OAuth1(
        client_key=config["X_API_KEY"],
        client_secret=config["X_API_SECRET"],
        resource_owner_key=config["X_ACCESS_TOKEN"],
        resource_owner_secret=config["X_ACCESS_SECRET"],
    )
    resp = requests.post(url, json={"text": text}, auth=auth, timeout=30)
    resp.raise_for_status()
    return resp.json()


# ─── Threads ──────────────────────────────────────────────

def _threads_create_container(text: str, config: dict) -> str:
    user_id = config["THREADS_USER_ID"]
    token = config["THREADS_ACCESS_TOKEN"]
    url = f"https://graph.threads.net/v1.0/{user_id}/threads"
    resp = requests.post(
        url,
        params={"access_token": token},
        json={"media_type": "TEXT", "text": text},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["id"]


def _threads_publish(container_id: str, config: dict) -> dict:
    user_id = config["THREADS_USER_ID"]
    token = config["THREADS_ACCESS_TOKEN"]
    url = f"https://graph.threads.net/v1.0/{user_id}/threads_publish"
    resp = requests.post(
        url,
        params={"access_token": token},
        json={"creation_id": container_id},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def post_to_threads(text: str, config: dict) -> dict:
    container_id = _threads_create_container(text, config)
    time.sleep(30)  # Meta recommends waiting 30s for upload processing before publishing
    return _threads_publish(container_id, config)


# ─── 統合 ─────────────────────────────────────────────────

def post_entry(entry: dict, config: dict) -> dict:
    results = {}
    post_to = config.get("POST_TO", "both")

    if post_to in ("x", "both") and entry.get("x_text"):
        try:
            results["x"] = post_to_x(entry["x_text"], config)
            print(f"  X投稿成功: {entry['id']}")
        except Exception as e:
            results["x_error"] = str(e)
            print(f"  X投稿失敗: {e}")

    if post_to in ("threads", "both") and entry.get("threads_text"):
        try:
            results["threads"] = post_to_threads(entry["threads_text"], config)
            print(f"  Threads投稿成功: {entry['id']}")
        except Exception as e:
            results["threads_error"] = str(e)
            print(f"  Threads投稿失敗: {e}")

    return results
