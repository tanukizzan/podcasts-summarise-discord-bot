"""Ollama による見出し生成"""

from __future__ import annotations

import re
from datetime import datetime

import ollama

from src.config import OLLAMA_MODEL, OLLAMA_TIMEOUT, LOGS_DIR


# ── ヘルパー ──

def _strip_think(text: str) -> str:
    """qwen3 の <think>...</think> タグを除去する。"""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


_client = ollama.Client(timeout=OLLAMA_TIMEOUT)


def _chat(messages: list[dict[str, str]]) -> str:
    """同期で Ollama chat API を呼び出し、応答テキストを返す。"""
    resp = _client.chat(model=OLLAMA_MODEL, messages=messages)
    raw = resp.message.content
    return _strip_think(raw)


# ── 見出し生成 ──

HEADLINES_PROMPT = """\
あなたはニュース編集者です。
以下のNHKラジオニュースの書き起こしから、各トピックの見出しを作成してください。

## 出力形式
- 見出しのみを箇条書きで出力する（本文不要）
- 各見出しは「▶ 」で始める
- 見出しには具体的な内容を含める（固有名詞・数値など）
  - 良い例: ▶ 日銀が追加利上げ決定、政策金利0.5%に引き上げ
  - 悪い例: ▶ 金融政策の変更
- トピックの登場順に並べる
- 見出し以外の文字は出力しないこと

## 書き起こし
{text}

/no_think
"""


def generate_headlines(transcript: str, run_id: str) -> str:
    """1件の書き起こしからコンパクトな見出しリストを生成する。"""
    print("[分析] 見出し生成中...")
    prompt = HEADLINES_PROMPT.format(text=transcript[:4000])
    reply = _chat([{"role": "user", "content": prompt}])

    log_path = LOGS_DIR / f"4_headlines_{run_id}.log"
    log_path.write_text(reply, encoding="utf-8")
    print(f"  [log] {log_path}")
    return reply


def analyze(transcripts: dict[str, str]) -> str:
    """最新1件の書き起こしから見出しを生成する。

    Returns: headlines テキスト
    """
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    # 最初（最新）の1件を使用
    first_stem = next(iter(transcripts))
    transcript = transcripts[first_stem]
    headlines = generate_headlines(transcript, run_id)
    return headlines
