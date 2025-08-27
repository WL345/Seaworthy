from discord import Guild
from discord.ext import commands
from main import Bot


class EventHandler(commands.Cog):
    def __init__(self, bot: Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print(f"Logged in as {self.bot.user}")
        try:
            synced = await self.bot.tree.sync()
            print(f"Commands synced - {len(synced)}:\n")
            for cmd in synced:
                print(f"</{cmd.name}:{cmd.id}>")

        except Exception as e:
            print(f"Error syncing commands: {e}")

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: Guild):
        self.bot.servers.remove(guild.id)
        await self.bot.db.remove_guild_settings(guild.id, "api_keys")
        await self.bot.db.remove_guild_settings(guild.id, "erlc_settings")


async def setup(bot):
    await bot.add_cog(EventHandler(bot))