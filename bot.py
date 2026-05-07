import os
import random
import asyncio
import serial
import discord
from discord.ext import tasks
from dotenv import load_dotenv

# .env ファイルから環境変数を読み込む
load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
SERIAL_PORT = os.getenv('SERIAL_PORT')

# ==========================================
# 編集エリア: ステータスメッセージと設定
# ==========================================
# 部屋が「暗い」と判定する明るさの基準値 (0〜255)
DARK_THRESHOLD = int(os.getenv('DARK_THRESHOLD', '50'))

# 明るい時のメッセージ候補 (この中からランダムで選ばれます)
BRIGHT_MESSAGES = [
    "✅ MDL室はオンラインです",
    "💻 MDLで作業中",
    "☕️ 誰かがいる…"
]

# 暗い時のメッセージ候補 (この中からランダムで選ばれます)
DARK_MESSAGES = [
    "💤 静寂のMDL",
    "😕 誰もいない",
    "❌ MDL室はオフラインです"
]
# ==========================================

if not TOKEN or TOKEN == 'your_discord_bot_token_here':
    print("エラー: DISCORD_TOKENが設定されていません。.envファイルを確認してください。")
    exit(1)

if not SERIAL_PORT:
    print("エラー: SERIAL_PORTが設定されていません。.envファイルを確認してください。")
    exit(1)

# Discord クライアントの初期化
intents = discord.Intents.default()
client = discord.Client(intents=intents)

# シリアル通信の初期化
try:
    print(f"{SERIAL_PORT} に接続しています...")
    # baudrateはmicro:bitのデフォルト(115200)
    ser = serial.Serial(SERIAL_PORT, 115200, timeout=1)
    print("シリアルポートに接続しました！")
except Exception as e:
    print(f"シリアルポートの接続に失敗しました: {e}")
    print("micro:bitが接続されているか、他のプログラムが使用していないか確認してください。")
    ser = None

@client.event
async def on_ready():
    print(f'Botがログインしました: {client.user}')
    print('---')
    # ステータス更新タスクを開始
    update_status_loop.start()

# テスト用の仮の明るさデータ (micro:bit未接続時に使用)
# この数値を変更して、Botの表示が変わるかテストできます
MOCK_LIGHT_LEVEL = 100 

# 前回の状態（"DARK" または "BRIGHT"）を記憶する変数
last_state = None

@tasks.loop(seconds=1)
async def update_status_loop():
    global last_state
    light_level = None

    # micro:bitが接続されている場合はシリアルから読み取る
    if ser and ser.in_waiting > 0:
        try:
            # バッファに溜まっている古いデータを全て読み飛ばし、最新のデータのみを取得する（遅延解消）
            while ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                if line.isdigit():
                    light_level = int(line)
        except UnicodeDecodeError:
            pass # シリアル通信のノイズなどは無視
        except Exception as e:
            print(f"エラーが発生しました: {e}")
    
    # micro:bitが未接続の場合は、テスト用の仮のデータを使用する
    elif not ser:
        light_level = MOCK_LIGHT_LEVEL

    # 明るさデータが取得できている場合、ステータスを更新
    if light_level is not None:
        # 現在の状態を判定
        if light_level < DARK_THRESHOLD:
            current_state = "DARK"
        else:
            current_state = "BRIGHT"
        
        # 状態（暗い/明るい）が変化した時だけDiscordを更新する (制限回避＆ランダムメッセージ)
        if current_state != last_state:
            if current_state == "DARK":
                message = random.choice(DARK_MESSAGES)
                status_type = discord.Status.idle
            else:
                message = random.choice(BRIGHT_MESSAGES)
                status_type = discord.Status.online
            
            # ステータスの更新 (明るさの数値はDiscord上からは非表示にし、スッキリさせます)
            activity = discord.CustomActivity(name=message)
            await client.change_presence(status=status_type, activity=activity)
            
            last_state = current_state
            print(f"状態変化: {current_state} (明るさ: {light_level}) -> ステータス: {message}")

@update_status_loop.before_loop
async def before_update_status():
    await client.wait_until_ready()

# Botの起動
try:
    client.run(TOKEN)
finally:
    if ser and ser.is_open:
        ser.close()
