"""Discord Webhook 送信"""

from __future__ import annotations

import json
import time

import requests

from src.config import DISCORD_WEBHOOK_URL


def post_to_discord(content: str) -> None:
    """テキストを Discord に投稿する。"""
    if not DISCORD_WEBHOOK_URL:
        print("[Discord] DISCORD_WEBHOOK_URL が未設定のためスキップします")
        return

    print("[Discord] 送信中...")
    _send_with_retry(content)
    print("[Discord] 送信完了")


def _send_with_retry(content: str, max_retries: int = 3) -> None:
    """Webhook POST（429 リトライ対応）。"""
    for attempt in range(max_retries):
        resp = requests.post(
            DISCORD_WEBHOOK_URL,
            json={"content": content},
            timeout=30,
        )

        if resp.status_code == 429:
            retry_after = resp.json().get("retry_after", 5)
            print(f"  [Discord] レートリミット。{retry_after}秒後にリトライ...")
            time.sleep(retry_after)
            continue

        resp.raise_for_status()
        return

    raise RuntimeError("Discord 送信に失敗しました（リトライ上限）")
