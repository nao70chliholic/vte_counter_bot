import os
import discord
from discord import app_commands
from dotenv import load_dotenv
from commands import setup_commands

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

def main():
    """メイン処理"""
    if not DISCORD_BOT_TOKEN or not CHANNEL_ID:
        print("エラー: DISCORD_BOT_TOKEN と CHANNEL_ID を .env ファイルに設定してください。")
        return

    # コマンドをセットアップ
    setup_commands(client, client.tree, CHANNEL_ID)

    try:
        client.run(DISCORD_BOT_TOKEN)
    except discord.errors.LoginFailure:
        print("エラー: ログインに失敗しました。DISCORD_BOT_TOKEN を確認してください。")
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}")

if __name__ == "__main__":
    main()