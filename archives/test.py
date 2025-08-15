import discord
from discord.ext import commands


class testCog(commands.Cog):
    def __init__(self, bot):
        self.bot: commands.Bot = bot

    @discord.app_commands.command(name="test", description="Do something")
    async def test(self, interaction: discord.Interaction, member: discord.Member):
        await interaction.response.defer(ephemeral=False)

        cached_member = interaction.guild.get_member(member.id) if interaction.guild else ""
        
        if cached_member and cached_member.activities:
            for activity in cached_member.activities:
                print(activity.type, activity.name)

        await interaction.delete_original_response()


async def setup(bot):
    await bot.add_cog(testCog(bot))