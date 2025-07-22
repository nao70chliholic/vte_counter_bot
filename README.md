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

以下のスクリプトを実行することで、Botをバックグラウンドで起動します。

```bash
bash start.sh
```

Botがオンラインになると、Discordの指定チャンネルでスラッシュコマンドが利用可能になります。

## 安定稼働のための運用方法

このBotは `screen` を利用して、ターミナルを閉じてもバックグラウンドで永続的に稼働するように設定されています。

`start.sh` スクリプトは、以下の処理を自動的に行います。

1.  古い `screen` セッションの残骸をクリーンアップ
2.  `discord_bot` という名前で新しい `screen` セッションを開始
3.  仮想環境を有効化
4.  `main.py` を実行

### 状態確認

以下のコマンドで、現在実行中の `screen` セッション（Botの稼働状況）を確認できます。

```bash
screen -ls
```

`(Detached)` と表示されていれば、正常にバックグラウンドで稼働しています。

### ログ確認・手動操作

Botの実行ログを確認したり、手動で操作したりする場合は、以下のコマンドでセッションに再接続（アタッチ）します。

```bash
screen -r discord_bot
```

セッションから抜けたい（デタッチしたい）場合は、 `Ctrl+A` を押した後に `D` を押してください。

### 停止方法

Botを停止するには、まずセッションに再接続し、`Ctrl+C` でPythonスクリプトを終了してください。その後、`exit` と入力して `screen` セッションを完全に終了します。

```bash
# 1. セッションに再接続
screen -r discord_bot

# 2. Botを停止 (Ctrl+C を押す)

# 3. セッションを終了
exit
```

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