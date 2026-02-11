"""NHK ラジオニュース RSS 取得 + MP3 ダウンロード"""

import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from src.config import RSS_URL, MAX_EPISODES, AUDIO_DIR

ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"


@dataclass
class Episode:
    title: str
    pub_date: str
    mp3_url: str
    duration: str
    local_path: Path


def fetch_episodes() -> list[Episode]:
    """RSS から最新 MAX_EPISODES 件の MP3 をダウンロードして Episode リストを返す。"""
    print(f"[RSS] フィードを取得中: {RSS_URL}")
    with urllib.request.urlopen(RSS_URL, timeout=30) as resp:
        tree = ET.parse(resp)

    items = tree.findall(".//item")[:MAX_EPISODES]
    print(f"[RSS] {len(items)} 件のエピソードを処理します")

    episodes = []
    for item in items:
        title = item.findtext("title", "")
        pub_date = item.findtext("pubDate", "")
        enclosure = item.find("enclosure")
        if enclosure is None:
            continue
        mp3_url = enclosure.get("url", "")
        duration = item.findtext(f"{{{ITUNES_NS}}}duration", "")

        # ファイル名: URLの末尾部分を使用
        filename = mp3_url.split("/")[-1]
        local_path = AUDIO_DIR / filename

        # ダウンロード（既存はスキップ）
        if local_path.exists():
            print(f"  [skip] {filename}")
        else:
            print(f"  [download] {filename}")
            urllib.request.urlretrieve(mp3_url, local_path)

        episodes.append(Episode(
            title=title,
            pub_date=pub_date,
            mp3_url=mp3_url,
            duration=duration,
            local_path=local_path,
        ))

    return episodes
