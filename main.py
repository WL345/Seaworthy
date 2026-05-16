import asyncio
import os

import discord
import roblox
from discord.ext import commands
from dotenv import load_dotenv

from clients.db_assistance import Database
from clients.prc_api import PRCClient, PRCCache
from clients.server_assistance import Servers

load_dotenv()
TOKEN = os.getenv("DEV_TOKEN")

intents = discord.Intents()
intents.guilds = True
intents.members = True
intents.presences = True

class Bot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    async def setup_hook(self) -> None:
        self.prc_api = PRCClient(bot=self, base_url="https://api.policeroleplay.community/v1/server")
        self.prc_cache = PRCCache()
        self.db = Database()
        self.servers = Servers()
        self.roblox = roblox.Client()

bot = Bot(command_prefix="--", intents=intents)
bot.owner_ids = [995686080030445578]  # If you see this, you can go ahead and add yourself 😉
bot.owner_id = 995686080030445578

async def load_extensions():
    # await bot.load_extension("cogs.__init__")
    # await bot.load_extension("seaworthy_cmds.__init__")
    await bot.load_extension("seaworthy_cmds.management")
    await bot.load_extension("cogs.events")
    await bot.load_extension("cogs.erlc")
    
    from utils import checks
    checks.setup_bot(bot)


async def main():
    await load_extensions()

    async with bot:
        await bot.start(str(TOKEN))
        await bot.change_presence(status=discord.Status.idle)

if __name__ == "__main__":
    asyncio.run(main())