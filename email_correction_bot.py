import discord
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
from discord.ext import commands
# .envファイルのパスを指定して読み込む
load_dotenv('.env')
DISCORD_TOKEN= os.getenv('DISCORD_TOKEN')
APPLICATION_ID = os.getenv('APPLICATION_ID')
GEMINI_API_KEY = os.getenv('api_key')

#intentsの設定
intents = discord.Intents.all()

# botのインスタンスを作成
bot = commands.Bot(command_prefix='/', intents=intents,application_id=APPLICATION_ID)
tree = bot.tree

#geminiの応答を生成
def generate(user_prompt):
    client = genai.Client(api_key=GEMINI_API_KEY)
    context = "私は大学生で、ラジオ番組を制作するサークルに所属しています。このサークルでは、地元地域の魅力を発信することを目的に、さまざまな地元企業や団体に取材を行っています。取材のアポやお礼などは、主にメールでやり取りしています。今後、取材先とのメールのやり取りについて、以下の観点から添削をお願いしたいです：日本語として文法的に間違っていないか表現として適切か、失礼な言い回しになっていないか,より良くするための改善点やアドバイス。あなたに送信している情報には個人情報が含まれないように匿名化していますので匿名化している点については考慮しなくて良いです。"
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        config=types.GenerateContentConfig(
            system_instruction= context),
        contents=user_prompt)
    return response.text

# ボットの起動時の処理
@bot.event
async def on_ready():
    await tree.sync()  # スラッシュコマンドの同期
    print('ログインしました')

@tree.command(name="correct", description="メール内容の添削を行います")
async def correct(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer() #応答まで時間がかかる場合に処理中のインジケータを表示
    response = generate(prompt) #処理中のインジケータを表示
    MAX_LENGTH = 2000
    # responseが長い場合は2000文字ごとに分割して送信
    chunks = [response[i:i+MAX_LENGTH] for i in range(0, len(response), MAX_LENGTH)]
    for chunk in chunks:
        await interaction.followup.send(chunk)


bot.run(DISCORD_TOKEN)

    