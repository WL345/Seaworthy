import asyncio
import discord
from discord.ext import commands

class StatusCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._task: asyncio.Task | None = None

    async def cog_unload(self):
        if self._task and not self._task.done():
            self._task.cancel()
            await self.bot.change_presence(activity=None, status=discord.Status.invisible)

    async def _status_loop(self):
        try:
            await self.bot.wait_until_ready()
            while True:
                await self.bot.change_presence(activity=discord.Activity(name=f"over {len(self.bot.guilds)} servers", type=discord.ActivityType.watching), status=discord.Status.idle)
                await asyncio.sleep(1800)
        except asyncio.CancelledError:
            pass

async def setup(bot: commands.Bot):
    cog = StatusCog(bot)
    await bot.add_cog(cog)

    if not cog._task or cog._task.done():
        cog._task = asyncio.create_task(cog._status_loop())