import argparse
import asyncio
import csv
import os
from collections import defaultdict
from datetime import datetime, timedelta

import discord
from dotenv import load_dotenv

# .envファイルから環境変数を読み込む
load_dotenv()

# 環境変数からDiscord Bot TokenとチャンネルIDを取得
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID_STR = os.getenv("CHANNEL_ID")
CHANNEL_ID = int(CHANNEL_ID_STR) if CHANNEL_ID_STR else None

# discord.pyのIntentsを設定
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True

# Discordクライアントを初期化
client = discord.Client(intents=intents)

async def fetch_messages(channel, days):
    """指定された期間のメッセージ履歴を取得する"""
    messages = []
    after = datetime.utcnow() - timedelta(days=days)
    async for message in channel.history(limit=None, after=after):
        messages.append(message)
    return messages

def count_messages_per_user_per_day(messages):
    """メッセージを投稿者と日付ごとにカウントする"""
    counts = defaultdict(lambda: defaultdict(int))
    for message in messages:
        date_str = message.created_at.strftime("%Y-%m-%d")
        counts[message.author.id][date_str] += 1
    return counts

def print_results(counts):
    """集計結果をターミナルに表形式で表示する"""
    print("{:<20} {:<12} {:<10}".format("Author ID", "Date", "Messages"))
    print("-" * 45)
    for author_id, daily_counts in sorted(counts.items()):
        for date, count in sorted(daily_counts.items()):
            print("{:<20} {:<12} {:<10}".format(author_id, date, count))

def save_results_to_csv(counts):
    """集計結果をCSVファイルに出力する"""
    with open("messages_per_user_per_day.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["author_id", "date", "message_count"])
        for author_id, daily_counts in sorted(counts.items()):
            for date, count in sorted(daily_counts.items()):
                writer.writerow([author_id, date, count])

@client.event
async def on_ready():
    """Botがログインしたときに実行される"""
    print(f"Logged in as {client.user}")

    # コマンドライン引数をパース
    parser = argparse.ArgumentParser(description="Discordのメッセージ投稿数を集計します。")
    parser.add_argument("--days", type=int, default=7, help="集計対象の過去日数を指定します（デフォルト: 7）")
    args = parser.parse_args()

    # チャンネルオブジェクトを取得
    if not CHANNEL_ID:
        print(f"Error: CHANNEL_IDが.envファイルに設定されていません。")
        await client.close()
        return
        
    channel = client.get_channel(CHANNEL_ID)
    if not channel:
        print(f"Error: Channel with ID {CHANNEL_ID} not found.")
        await client.close()
        return

    print(f"Fetching messages from channel: {channel.name}...")
    messages = await fetch_messages(channel, args.days)
    
    if not messages:
        print("No messages found in the specified period.")
        await client.close()
        return

    counts = count_messages_per_user_per_day(messages)

    print("\n--- Message Counts ---")
    print_results(counts)

    save_results_to_csv(counts)
    print("\nResults saved to messages_per_user_per_day.csv")

    await client.close()

async def main():
    """メイン処理"""
    if not DISCORD_BOT_TOKEN:
        print("Error: DISCORD_BOT_TOKEN must be set in .env file.")
        return
    
    try:
        await client.start(DISCORD_BOT_TOKEN)
    except discord.errors.LoginFailure:
        print("Error: Failed to log in. Please check your DISCORD_BOT_TOKEN.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    asyncio.run(main())