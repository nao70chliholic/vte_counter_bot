# Discord #VTE 投稿数カウンターBot

指定したDiscordチャンネルで、自分の `#VTE` を含む投稿数をカウントするBotです。

## セットアップ

1. **リポジトリをクローンします**
   ```bash
   git clone https://github.com/your_username/your_repository.git
   cd your_repository
   ```

2. **Python 仮想環境を作成・有効化します**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **必要なライブラリをインストールします**
   ```bash
   pip install -r requirements.txt
   ```

4. **環境変数を設定します**
   `.env.example` を参考に `.env` ファイルを作成し、お使いの Bot トークンとチャンネル ID を設定します。

   ```
   DISCORD_BOT_TOKEN=your_token_here
   CHANNEL_ID=your_channel_id_here
   ```

## 実行方法

以下のコマンドでBotを起動します。

```bash
python main.py
```

Botがオンラインになると、Discordの指定チャンネルでスラッシュコマンドが利用可能になります。

## 使い方

Discordのテキスト入力欄で `/` を入力すると、コマンドリストが表示されます。

### `/count_vte`

自分の `#VTE` 投稿数をカウントします。

**オプション:**

- `days` (数値, 任意): 過去N日間の投稿を集計します。 (デフォルト: 7日)
- `start_date` (文字列, 任意): 集計を開始する日付を `YYYY-MM-DD` 形式で指定します。
- `end_date` (文字列, 任意): 集計を終了する日付を `YYYY-MM-DD` 形式で指定します。

**実行例:**

- `/count_vte`
  - 過去7日間の投稿数をカウントします。
- `/count_vte days:30`
  - 過去30日間の投稿数をカウントします。
- `/count_vte start_date:2025-07-01 end_date:2025-07-10`
  - 2025年7月1日から2025年7月10日までの投稿数をカウントします。