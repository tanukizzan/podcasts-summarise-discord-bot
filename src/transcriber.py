"""mlx-whisper による音声文字起こし"""

from __future__ import annotations

from typing import TYPE_CHECKING

import mlx_whisper

from src.config import WHISPER_MODEL, TRANSCRIPTS_DIR

if TYPE_CHECKING:
    from src.rss_fetcher import Episode


def transcribe_episodes(episodes: list[Episode]) -> dict[str, str]:
    """全エピソードを文字起こしし、{ファイル名stem: テキスト} の辞書を返す。"""
    print(f"[Whisper] モデル '{WHISPER_MODEL}' を使用")

    transcripts: dict[str, str] = {}
    for i, ep in enumerate(episodes, 1):
        stem = ep.local_path.stem
        txt_path = TRANSCRIPTS_DIR / f"{stem}.txt"

        if txt_path.exists():
            print(f"  [{i}/{len(episodes)}] [skip] {stem}")
            text = txt_path.read_text(encoding="utf-8")
        else:
            print(f"  [{i}/{len(episodes)}] 文字起こし中: {ep.title}")
            result = mlx_whisper.transcribe(
                str(ep.local_path),
                path_or_hf_repo=WHISPER_MODEL,
                language="ja",
            )
            text = result["text"]
            txt_path.write_text(text, encoding="utf-8")

        transcripts[stem] = text

    return transcripts
