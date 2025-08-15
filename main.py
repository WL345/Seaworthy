import discord
import os
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.all()

"""
activity = discord.
CustomActivity(name="hey")
Game(name="a game")
Streaming(name="code", url="https://www.twitch.tv/wl345") # link must be twitch to be "watchable"
Activity(type=discord.ActivityType.watching, name="over people")
Activity(type=discord.ActivityType.listening, name="something")
Activity(type=discord.ActivityType.competing, name="a thing")

"""
bot = commands.Bot(command_prefix="--", intents=intents)
bot.owner_ids = [995686080030445578]  # If you see this, you can go ahead and add yourself 😉
bot.owner_id = 995686080030445578

@bot.event
async def on_ready():
    await load_extensions()

    print(f"Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Commands synced - {len(synced)}:\n")
        for cmd in synced:
            print(f"</{cmd.name}:{cmd.id}>")

    except Exception as e:
        print(f"Error syncing commands: {e}")

##############################


async def load_extensions():
    await bot.load_extension("utils.update_server_count")

    for fn in os.listdir("./cogs"):
        if fn.endswith(".py"):
            if fn.startswith("__"):
                continue
            await bot.load_extension(f"cogs.{fn[:-3]}")


bot.run(str(TOKEN))

