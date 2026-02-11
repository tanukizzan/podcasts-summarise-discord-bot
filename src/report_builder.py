"""Markdown レポートの組み立て・保存"""

from __future__ import annotations

import email.utils
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from src.config import REPORTS_DIR

if TYPE_CHECKING:
    from src.rss_fetcher import Episode

_WEEKDAYS = ["月", "火", "水", "木", "金", "土", "日"]


def _format_pub_date(pub_date: str) -> str:
    """RFC 2822 の pub_date を '2月11日（水）12時' 形式に変換する。"""
    dt = email.utils.parsedate_to_datetime(pub_date)
    wd = _WEEKDAYS[dt.weekday()]
    return f"{dt.month}月{dt.day}日（{wd}）{dt.hour}時"


def build_report(
    episodes: list[Episode],
    article: str,
) -> tuple[str, Path]:
    """レポートを組み立てて保存する。

    Returns: (report_text, saved_path)
    """
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")

    # ヘッダー（放送日時）
    if episodes:
        pub_str = _format_pub_date(episodes[0].pub_date)
        header = f"📰 NHKラジオニュース — {pub_str}\n\n"
    else:
        header = "📰 NHKラジオニュース\n\n"

    # 本文
    body = article + "\n\n"

    # フッター
    footer = (
        "*AIによる要約のため事実と異なる場合があります。*\n"
    )

    report = header + body

    path = REPORTS_DIR / f"report_{timestamp}.md"
    path.write_text(report, encoding="utf-8")
    print(f"[レポート] 保存: {path}")
    return report, path
