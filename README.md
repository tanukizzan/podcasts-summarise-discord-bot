# NHK ラジオニュース分析 Bot

NHK ラジオニュースのポッドキャスト（RSS）から最新 1 件の放送を取得し、文字起こし → 見出し生成 → Discord 投稿までを自動で行う Python スクリプト。

全行程をローカルで完結させる。外部 API キー不要。

## 処理フロー

```
RSS (MP3) → Whisper 文字起こし → Ollama 見出し生成 → Discord
```

1. **RSS 取得**: NHK ラジオニュースの RSS から最新 1 件の MP3 をダウンロード
2. **文字起こし**: mlx-whisper (large-v3-turbo) で日本語テキストに変換
3. **見出し生成**: Ollama (qwen3:4b) で書き起こしから各トピックの見出しを生成
4. **Discord 送信**: Webhook で放送日時ヘッダー付きの見出しリストを投稿
5. **クリーンアップ**: 処理済みの音声・文字起こしファイルを自動削除

### Discord 出力イメージ

```
📰 NHKラジオニュース — 2月11日（水）12時

▶ 日銀が追加利上げ決定、政策金利0.5%に引き上げ
▶ スキージャンプ混合団体で日本が銅メダル獲得
▶ 自民党が食料品消費税ゼロの実現へ超党派会議を検討
▶ NY株式ダウ平均52ドル高、円相場は154円台前半
```

## 必要環境

| 項目 | 要件 |
|------|------|
| OS | macOS (Apple Silicon) |
| Python | 3.9 以上 |
| ffmpeg | Whisper の依存 |
| Ollama | qwen3:4b モデルがプル済みであること |

## セットアップ

```bash
# ffmpeg（未インストールの場合）
brew install ffmpeg

# venv 作成 + 依存パッケージ
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 使い方

```bash
source venv/bin/activate && python main.py
```

Ollama が起動していれば、RSS 取得から Discord 送信まで自動で実行される。
`DISCORD_WEBHOOK_URL` が未設定の場合は Discord 送信をスキップし、レポートファイルのパスを表示する。

### 出力先

| ディレクトリ | 内容 |
|---|---|
| `data/reports/` | 生成された Markdown レポート |
| `data/logs/` | 分析ログ / launchd 自動実行時のログ |

音声ファイル (`data/audio/`) と文字起こしファイル (`data/transcripts/`) は処理完了後に自動削除される。

## Discord 連携

### 1. Webhook URL の取得

1. Discord サーバーの投稿先チャンネルを開く
2. **チャンネルの編集**（歯車アイコン）→ **連携サービス** → **ウェブフック**
3. **新しいウェブフック** をクリックし、名前（例: `NHK ニュース Bot`）を設定
4. **ウェブフック URL をコピー** をクリック

### 2. `.env` に設定

```bash
# .env
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxxx/yyyy
```

レートリミット（429）発生時は `Retry-After` に従い自動リトライする（最大 3 回）。

## ディレクトリ構成

```
├── .env                     # DISCORD_WEBHOOK_URL
├── .gitignore
├── requirements.txt
├── main.py                  # エントリーポイント
├── com.morning-news.plist   # launchd 設定
├── src/
│   ├── config.py            # 設定・定数
│   ├── rss_fetcher.py       # RSS 取得 + MP3 ダウンロード
│   ├── transcriber.py       # Whisper 文字起こし
│   ├── analyzer.py          # Ollama 見出し生成
│   ├── report_builder.py    # レポート組み立て
│   └── discord_poster.py    # Webhook 送信
└── data/                    # 実行時データ（gitignore 対象）
```
