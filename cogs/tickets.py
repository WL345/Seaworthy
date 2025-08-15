import discord
import config
from discord.ext import commands

class ReasonModal(discord.ui.Modal, title="Reason"):
    def __init__(self, ticket):
        self.ticket = ticket
        if self.ticket == "support":
            self.reason = discord.ui.TextInput(label="Support Reason", style=discord.TextStyle.paragraph, placeholder="Why are you opening a support ticket?", min_length=10)
        elif self.ticket == "bug":
            self.reason = discord.ui.TextInput(label="Bug Report", style=discord.TextStyle.paragraph, placeholder="What is the bug that you found?")
    
    async def on_submit(self, interaction: discord.Interaction):
        return self.reason
            
    
class TicketsGroup(commands.GroupCog, group_name="tickets"):
    @discord.app_commands.command(name="setup")
    @discord.app_commands.guilds(config.TESTING_GUILD)
    async def setup(self, interaction: discord.Interaction):
        class OpenTicketView(discord.ui.View):
            @discord.ui.button(label="General Support", custom_id="tickets-support", style=discord.ButtonStyle.green, emoji="🎫")
            async def support_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                reason = await interaction.response.send_modal(ReasonModal("support"))
                embed = discord.Embed(
                    title=f"Support ticket - {interaction.user.name}",
                    description=f"""
                    Hey there {interaction.user.mention}! Please be patient until one of our staff members can assist you. In the meantime, add as much as you can about your inquery, so we can speed up the process!
                    
                    ```{reason}""",
                    color=config.colors.SEAWORTHY_BLUE
                )
                embed.set_author(name="Seaworthy Services", icon_url=config)