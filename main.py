
import os
import discord
from discord import app_commands
from dotenv import load_dotenv
from datetime import datetime, timedelta
import pytz
import csv
import io

# .envファイルから環境変数を読み込む
load_dotenv()

# 環境変数からDiscord Bot Tokenと各種IDを取得
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID_STR = os.getenv("CHANNEL_ID")
CHANNEL_ID = int(CHANNEL_ID_STR) if CHANNEL_ID_STR else None
ADMIN_USER_ID_STR = os.getenv("ADMIN_USER_ID")
ADMIN_USER_ID = int(ADMIN_USER_ID_STR) if ADMIN_USER_ID_STR else None


# discord.pyのIntentsを設定
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.members = True

# Discordクライアントとコマンドツリーを初期化
class MyClient(discord.Client):
    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

client = MyClient(intents=intents)

# 管理者チェック
def is_admin(interaction: discord.Interaction) -> bool:
    """コマンド実行者が管理者かどうかをチェックする"""
    print(f"デバッグ: チェック実行者ID: {interaction.user.id}, 管理者ID from .env: {ADMIN_USER_ID}")
    print(f"デバッグ: IDの型 - 実行者: {type(interaction.user.id)}, 管理者: {type(ADMIN_USER_ID)}")
    print(f"デバッグ: IDは一致するか？ -> {interaction.user.id == ADMIN_USER_ID}")
    return interaction.user.id == ADMIN_USER_ID

@client.event
async def on_ready():
    """Botがログインしたときに実行される"""
    print(f"Logged in as {client.user}")

    if not ADMIN_USER_ID:
        print("警告: ADMIN_USER_IDが設定されていません。管理者コマンドは使用できません。")

    if CHANNEL_ID:
        channel = client.get_channel(CHANNEL_ID)
        if channel:
            guild = channel.guild
            client.tree.copy_global_to(guild=guild)
            await client.tree.sync(guild=guild)
            print(f"Commands synced to guild: {guild.name}")
        else:
            print(f"エラー: チャンネル {CHANNEL_ID} が見つかりません。")
            await client.close()
            return
    else:
        await client.tree.sync()
        print("Commands synced globally.")

    print("Ready to receive slash commands.")

@client.tree.command(name="count_vte", description="指定した期間のあなたの #VTE 投稿数をカウントします。")
@app_commands.describe(
    days="過去何日分を集計するか（デフォルト: 7）",
    start_date="開始日 (YYYY-MM-DD)",
    end_date="終了日 (YYYY-MM-DD)"
)
async def count_vte(interaction: discord.Interaction, days: int = None, start_date: str = None, end_date: str = None):
    """指定された期間の #VTE 投稿数をカウントするスラッシュコマンド"""
    print(f"Command /count_vte received from {interaction.user}")
    await interaction.response.defer(thinking=True)
    print("Interaction deferred.")

    user_id = interaction.user.id
    channel = client.get_channel(CHANNEL_ID)

    if not channel:
        print("Error: Channel not found.")
        await interaction.followup.send("エラー: 対象チャンネルが見つかりません。")
        return

    # 日付範囲の決定
    jst = pytz.timezone('Asia/Tokyo')
    now = datetime.now(jst)
    display_period = ""
    
    try:
        if start_date and end_date:
            start_dt = jst.localize(datetime.strptime(start_date, "%Y-%m-%d"))
            end_dt = jst.localize(datetime.strptime(end_date, "%Y-%m-%d")) + timedelta(days=1)
            if start_dt >= end_dt:
                await interaction.followup.send("エラー: 終了日は開始日より後の日付にしてください。")
                return
            display_period = f"{start_date} ～ {end_date}"
        elif days is not None:
            end_dt = now
            start_dt = now - timedelta(days=days)
            display_period = f"{start_dt.strftime('%Y-%m-%d')} ～ {end_dt.strftime('%Y-%m-%d')}"
        else: # デフォルト
            days = 7
            end_dt = now
            start_dt = now - timedelta(days=days)
            display_period = f"{start_dt.strftime('%Y-%m-%d')} ～ {end_dt.strftime('%Y-%m-%d')}"
            
    except ValueError:
        await interaction.followup.send("エラー: 日付の形式が正しくありません。YYYY-MM-DD 形式で入力してください。")
        return
    
    print(f"Date range for query: {start_dt} to {end_dt}")

    # メッセージ履歴の取得とカウント
    print("Fetching messages...")
    count = 0
    async for message in channel.history(limit=None, after=start_dt, before=end_dt):
        if message.author.id == user_id and "#VTE" in message.content:
            count += 1
    print(f"Finished fetching. Found {count} matching messages.")

    # 結果をフォーマットして返信
    embed = discord.Embed(
        title=f"{interaction.user.display_name}さんの #VTE 投稿数",
        color=discord.Color.blue()
    )
    embed.add_field(name="期間", value=display_period, inline=False)
    embed.add_field(name="合計", value=f"{count} メッセージ", inline=False)
    
    await interaction.followup.send(embed=embed)
    print("Response sent.")


@client.tree.command(name="count_vte_all", description="指定期間の全ユーザーの #VTE 投稿数を日別に集計します。")
@app_commands.describe(
    days="過去何日分を集計するか（デフォルト: 7）",
    start_date="開始日 (YYYY-MM-DD)",
    end_date="終了日 (YYYY-MM-DD)"
)
async def count_vte_all(interaction: discord.Interaction, days: int = None, start_date: str = None, end_date: str = None):
    """【全員用】全ユーザーの#VTE投稿数を日別にカウントし、CSVで出力する"""
    print(f"Command /count_vte_all received from {interaction.user}")
    await interaction.response.defer(thinking=True)

    channel = client.get_channel(CHANNEL_ID)
    if not channel:
        await interaction.followup.send("エラー: 対象チャンネルが見つかりません。")
        return

    # 日付範囲の決定
    jst = pytz.timezone('Asia/Tokyo')
    now = datetime.now(jst)
    display_period = ""
    
    try:
        if start_date and end_date:
            start_dt = jst.localize(datetime.strptime(start_date, "%Y-%m-%d"))
            end_dt = jst.localize(datetime.strptime(end_date, "%Y-%m-%d")) + timedelta(days=1)
            if start_dt >= end_dt:
                await interaction.followup.send("エラー: 終了日は開始日より後の日付にしてください。")
                return
            display_period = f"{start_date} ～ {end_date}"
        elif days is not None:
            end_dt = now
            start_dt = now - timedelta(days=days)
            display_period = f"{start_dt.strftime('%Y-%m-%d')} ～ {end_dt.strftime('%Y-%m-%d')}"
        else: # デフォルト
            days = 7
            end_dt = now
            start_dt = now - timedelta(days=days)
            display_period = f"{start_dt.strftime('%Y-%m-%d')} ～ {end_dt.strftime('%Y-%m-%d')}"
            
    except ValueError:
        await interaction.followup.send("エラー: 日付の形式が正しくありません。YYYY-MM-DD 形式で入力してください。")
        return

    # メッセージ履歴の取得とカウント
    user_day_counts = {}
    async for message in channel.history(limit=None, after=start_dt, before=end_dt):
        if "#VTE" in message.content:
            user_name = message.author.display_name
            post_date = message.created_at.astimezone(jst).strftime('%Y-%m-%d')
            
            if (user_name, post_date) not in user_day_counts:
                user_day_counts[(user_name, post_date)] = 0
            user_day_counts[(user_name, post_date)] += 1

    # CSVファイルを作成
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["User", "Date", "Count"])
    
    # ユーザー名、日付でソート
    sorted_counts = sorted(user_day_counts.items(), key=lambda item: (item[0][0], item[0][1]))

    for (user, date), count in sorted_counts:
        writer.writerow([user, date, count])
    
    output.seek(0)
    
    # 結果をファイルとして送信
    embed = discord.Embed(
        title="全ユーザーの #VTE 投稿数（日別）",
        description=f"集計期間: {display_period}",
        color=discord.Color.green()
    )
    await interaction.followup.send(
        embed=embed,
        file=discord.File(output, "messages_per_user_per_day.csv")
    )

def main():
    """メイン処理"""
    if not DISCORD_BOT_TOKEN or not CHANNEL_ID:
        print("エラー: DISCORD_BOT_TOKEN と CHANNEL_ID を .env ファイルに設定してください。")
        return

    try:
        client.run(DISCORD_BOT_TOKEN)
    except discord.errors.LoginFailure:
        print("エラー: ログインに失敗しました。DISCORD_BOT_TOKEN を確認してください。")
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}")

if __name__ == "__main__":
    main()