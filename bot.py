import discord
from discord.ext import commands, tasks
import yt_dlp

# =========================
# CONFIG
# =========================

import os

TOKEN = os.getenv("TOKEN")
bot.run(TOKEN)
GUILD_ID = 1501632833888981002
VOICE_CHANNEL_ID = 1501632834417328247

# =========================
# INTENTS
# =========================

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="?", intents=intents)

# =========================
# EMBED HELPER
# =========================

def make_embed(title: str, description: str, color=0x00ffcc):
    return discord.Embed(
        title=title,
        description=description,
        color=color
    )

# =========================
# AUTO JOIN VOICE
# =========================

async def join_voice():
    guild = bot.get_guild(GUILD_ID)

    if guild is None:
        print("Guild not found")
        return

    channel = guild.get_channel(VOICE_CHANNEL_ID)

    if channel is None:
        print("Voice channel not found")
        return

    if guild.voice_client is None:
        try:
            await channel.connect(reconnect=True)
            print(f"Connected to {channel.name}")
        except Exception as e:
            print(f"Error joining VC: {e}")

# =========================
# READY EVENT
# =========================

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

    await join_voice()
    reconnect_loop.start()

# =========================
# RECONNECT LOOP
# =========================

@tasks.loop(seconds=30)
async def reconnect_loop():

    for guild in bot.guilds:

        vc = guild.voice_client

        if vc is None or not vc.is_connected():

            channel = guild.get_channel(VOICE_CHANNEL_ID)

            if channel:
                try:
                    await channel.connect(reconnect=True)
                    print("Reconnected")
                except Exception as e:
                    print(f"Reconnect failed: {e}")

# =========================
# COMMANDS
# =========================

@bot.command()
async def ping(ctx):
    embed = make_embed(
        "🏓 Pong!",
        f"Latency: **{round(bot.latency * 1000)}ms**"
    )
    await ctx.send(embed=embed)

# -------------------------
# JOIN
# -------------------------
@bot.command()
async def join(ctx):

    if not ctx.author.voice:
        await ctx.send(embed=make_embed("❌ Error", "Join a voice channel first", 0xff0000))
        return

    channel = ctx.author.voice.channel
    vc = ctx.voice_client

    try:
        if vc is None:
            await channel.connect()
        else:
            await vc.move_to(channel)

        await ctx.send(embed=make_embed("🎧 Connected", f"Joined **{channel.name}**"))

    except Exception as e:
        await ctx.send(embed=make_embed("❌ Error", str(e), 0xff0000))

# -------------------------
# LEAVE
# -------------------------
@bot.command()
async def leave(ctx):

    vc = ctx.voice_client

    if vc and vc.is_connected():
        await vc.disconnect()
        await ctx.send(embed=make_embed("👋 Left Voice", "Disconnected successfully"))
    else:
        await ctx.send(embed=make_embed("⚠️ Not Connected", "I'm not in a voice channel", 0xffaa00))

# -------------------------
# PLAY MUSIC
# -------------------------
@bot.command()
async def play(ctx, url: str):

    if not ctx.voice_client:
        await ctx.invoke(join)

    vc = ctx.voice_client

    try:
        with yt_dlp.YoutubeDL({"format": "bestaudio/best"}) as ydl:
            info = ydl.extract_info(url, download=False)
            stream_url = info["url"]
            title = info.get("title", "Unknown")

        source = await discord.FFmpegOpusAudio.from_probe(stream_url)
        vc.play(source)

        await ctx.send(embed=make_embed("🎶 Now Playing", f"**{title}**"))

    except Exception as e:
        await ctx.send(embed=make_embed("❌ Error", str(e), 0xff0000))

# -------------------------
# STOP MUSIC
# -------------------------
@bot.command()
async def stop(ctx):

    vc = ctx.voice_client

    if vc and vc.is_playing():
        vc.stop()
        await ctx.send(embed=make_embed("⏹ Stopped", "Playback stopped"))
    else:
        await ctx.send(embed=make_embed("⚠️ Nothing Playing", "No active audio", 0xffaa00))

# =========================
# RUN BOT
# =========================

bot.run(TOKEN)