import discord
import config
from discord.ext import commands

class SayCog(commands.Cog):
    def __init__(self, bot):
        self.bot: commands.Bot = bot

    @discord.app_commands.command(name="say", description="Say something as Seaworthy.")
    @discord.app_commands.describe(message="The message you want to send", reply_id="If replying to a message, whats the ID?")
    async def say(self, interaction: discord.Interaction, message: str, reply_id: str | None = None):
        assert interaction.channel is not None, "interaction channel isnt none"
        channel = await self.bot.fetch_channel(interaction.channel.id)
        if not isinstance(channel, discord.TextChannel):   # program got angry cause "it could be used in a forum or category" or smth
            await interaction.response.send_message(config.unknown_error_message("This command can only be used in text channels."), ephemeral=True)
            return
        if reply_id:
            reply_to = await channel.fetch_message(int(reply_id))
            await reply_to.reply(message, mention_author=False)
        else:
            await channel.send(message)
        await interaction.response.send_message("Successfully sent!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(SayCog(bot))
