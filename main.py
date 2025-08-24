import asyncio
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DEV_TOKEN")

intents = discord.Intents()
intents.guilds = True
intents.members = True
intents.presences = True


bot = commands.Bot(command_prefix="--", intents=intents)
bot.owner_ids = [995686080030445578]  # If you see this, you can go ahead and add yourself 😉
bot.owner_id = 995686080030445578

async def load_extensions(): 
    await bot.load_extension("cogs.__init__")
    await bot.load_extension("seaworthy_cmds.__init__")
    await bot.load_extension("utils.events")
    await bot.load_extension("utils.update_server_count")

async def main():
    await load_extensions()

    async with bot:
        await bot.start(str(TOKEN))

asyncio.run(main())