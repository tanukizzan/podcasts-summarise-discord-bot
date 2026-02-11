#!/usr/bin/env python3
"""NHK ラジオニュース分析 — メインスクリプト"""

import sys
import traceback


def main() -> None:
    print("=" * 50)
    print("NHK ラジオニュース分析を開始します")
    print("=" * 50)

    # Step 1: RSS取得 + MP3ダウンロード
    print("\n[Step 1/5] RSS取得 + MP3ダウンロード")
    from src.rss_fetcher import fetch_episodes
    episodes = fetch_episodes()
    if not episodes:
        print("エピソードが見つかりませんでした。終了します。")
        return

    # Step 2: 文字起こし
    print("\n[Step 2/5] Whisper 文字起こし")
    from src.transcriber import transcribe_episodes
    transcripts = transcribe_episodes(episodes)

    # Step 3: トピック分析
    print("\n[Step 3/5] Ollama トピック分析")
    from src.analyzer import analyze
    article = analyze(transcripts)

    # Step 4: レポート生成
    print("\n[Step 4/5] レポート生成")
    from src.report_builder import build_report
    full_report, report_path = build_report(episodes, article)

    # Step 5: Discord送信
    print("\n[Step 5/5] Discord 送信")
    from src.discord_poster import post_to_discord
    post_to_discord(full_report)

    # クリーンアップ: 音声ファイルと文字起こしファイルを削除
    print("\n[クリーンアップ] 一時ファイルを削除中...")
    from src.config import TRANSCRIPTS_DIR
    for ep in episodes:
        if ep.local_path.exists():
            ep.local_path.unlink()
            print(f"  [削除] {ep.local_path.name}")
        txt_path = TRANSCRIPTS_DIR / f"{ep.local_path.stem}.txt"
        if txt_path.exists():
            txt_path.unlink()
            print(f"  [削除] {txt_path.name}")

    print("\n" + "=" * 50)
    print("完了しました")
    print(f"レポート: {report_path}")
    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
