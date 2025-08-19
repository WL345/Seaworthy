import asyncio
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.all()

bot = commands.Bot(command_prefix="--", intents=intents)
bot.owner_ids = [995686080030445578]  # If you see this, you can go ahead and add yourself 😉
bot.owner_id = 995686080030445578

async def main():
    async with bot:
        await bot.load_extension("utils.events")  # Load event handler & other cogs
        await bot.start(str(TOKEN))

asyncio.run(main())