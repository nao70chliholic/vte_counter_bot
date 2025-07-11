# Discord 投稿数 日次集計ツール

指定した Discord チャンネルからメッセージ履歴を取得し、投稿者×日付ごとに投稿数をカウントするツールです。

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

以下のコマンドでスクリプトを実行します。

- **過去 7 日間（デフォルト）を集計**
  ```bash
  python main.py
  ```

- **過去 30 日間を集計**
  ```bash
  python main.py --days 30
  ```

## 出力

- **ターミナル**
  集計結果が表形式で表示されます。

- **CSV ファイル**
  `messages_per_user_per_day.csv` というファイル名で結果が出力されます。
