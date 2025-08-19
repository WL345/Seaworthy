from discord import Guild
from discord.ext import commands
from storage.db_assistance import remove_guild, remove_guild_DB

async def load_extensions(bot): 
    await bot.load_extension("utils.update_server_count")
    await bot.load_extension("cogs.__init__")
    await bot.load_extension("seaworthy_cmds.__init__")

class EventHandler(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        await load_extensions(self.bot)
     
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
        remove_guild(guild.id)
        await remove_guild_DB(guild.id, "api_keys")
        await remove_guild_DB(guild.id, "erlc_settings")


async def setup(bot: commands.Bot):
    await bot.add_cog(EventHandler(bot))