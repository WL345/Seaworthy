import discord
from discord.ext import commands


class testCog(commands.Cog):
    def __init__(self, bot):
        self.bot: commands.Bot = bot

    @discord.app_commands.command(name="test", description="Do something")
    async def test(self, interaction: discord.Interaction, id: str):
        user = await self.bot.fetch_user(int(id))
        
        if user:
            print(user)
            tag_guild = user.primary_guild
            
            if tag_guild.id:
                print(tag_guild)
                try:
                    guild = await self.bot.fetch_guild_preview(tag_guild.id)
                    print(guild)
                except Exception as e:
                    print(e)
        print(guild)

async def setup(bot):
    await bot.add_cog(testCog(bot))