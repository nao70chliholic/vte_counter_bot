#!/bin/bash

SESSION_NAME="discord_bot"

# 古い "dead" セッションをクリーンアップ
screen -wipe > /dev/null 2>&1

# 指定した名前の screen セッションが既に存在するか確認
if screen -ls | grep -q "$SESSION_NAME"; then
  echo "セッション '$SESSION_NAME' は既に実行中です。"
  exit 1
fi

# screen セッションをデタッチモードで開始
echo "セッション '$SESSION_NAME' を開始します..."
screen -d -m -S $SESSION_NAME

# 仮想環境の有効化と Python スクリプトの実行コマンドを送信
screen -S $SESSION_NAME -X stuff "source venv/bin/activate
"
screen -S $SESSION_NAME -X stuff "unset DISCORD_BOT_TOKEN
"
screen -S $SESSION_NAME -X stuff "python3 main.py > bot.log 2>&1
"

echo "'$SESSION_NAME' セッションでアプリケーションを起動しました。"
echo "確認コマンド: screen -ls"
echo "ログ確認コマンド: screen -r $SESSION_NAME"
