import discord
from discord import app_commands
from datetime import datetime, timedelta
import pytz
import csv
import io

def setup_commands(client: discord.Client, tree: app_commands.CommandTree, CHANNEL_ID: int):
    @tree.command(name="count_vte", description="指定した期間のあなたの #VTE 投稿数をカウントします。")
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


    @tree.command(name="count_vte_all", description="指定期間の全ユーザーの #VTE 投稿数を日別に集計します。")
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
