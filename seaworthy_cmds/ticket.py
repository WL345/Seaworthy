import asyncio
import io
import time

import discord
from discord.ext import commands

import config


class ReasonModal(discord.ui.Modal, title="Reason"):
    def __init__(self, ticket):
        super().__init__()
        self.ticket = ticket
        self.future: asyncio.Future[str] = asyncio.get_event_loop().create_future()
        
        if self.ticket == "support":
            self.reason = discord.ui.TextInput(label="Support Reason", style=discord.TextStyle.paragraph, placeholder="Why are you opening a support ticket?", min_length=10)
        elif self.ticket == "bug":
            self.reason = discord.ui.TextInput(label="Bug Report", style=discord.TextStyle.paragraph, placeholder="What is the bug that you found?")
        self.add_item(self.reason)
    
    async def on_submit(self, interaction: discord.Interaction):
        if not self.future.done():
            self.future.set_result(self.reason.value)
        await interaction.response.defer()

    async def on_error(self, error: Exception, interaction: discord.Interaction):
        if not self.future.done():
            self.future.set_exception(error)
        await interaction.response.send_message("Something went wrong.", ephemeral=True)

class TicketButtons(discord.ui.View):
    def __init__(self, bot, open_user, ticket_type):
        super().__init__(timeout=None)
        self.bot = bot
        self.open_user = open_user
        self.claim_user = None
        self.ticket_type = ticket_type
        
        if self.ticket_type == "bug":
            self.remove_item(self.claim_ticket)
    
    @discord.ui.button(label="Claim Ticket", style=discord.ButtonStyle.green, emoji="📥", custom_id="ticket:claim")
    async def claim_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        assert interaction.guild
        staff_role = interaction.guild.get_role(1404931973251600559)
        member = interaction.guild.get_member(interaction.user.id)
        if not member:
            return await interaction.response.send_message("There was a problem claiming the ticket.\nMEMBER_NOT_FOUND", ephemeral=True)
        if staff_role not in member.roles and not member.guild_permissions.manage_guild:
            return await interaction.response.send_message("You lack the required permissons to claim this ticket.", ephemeral=True)       
        
        button.disabled = True
        self.claim_user = interaction.user
        embed = discord.Embed(
            title="Ticket Claimed",
            description=f"This ticket was claimed by {self.claim_user.mention}.",
            color=config.colors.WARNING_ORANGE
        )
        await interaction.response.send_message(embed=embed)
            
    
    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.red, emoji="⛔", custom_id="ticket:close")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        assert interaction.guild
        staff_role = interaction.guild.get_role(1404931973251600559)
        member = interaction.guild.get_member(interaction.user.id)
        if not member:
            return await interaction.response.send_message("There was a problem closing the ticket.\nMEMBER_NOT_FOUND", ephemeral=True)
        if staff_role not in member.roles and not member.guild_permissions.manage_guild:
            return await interaction.response.send_message("You lack the required permissons to close this ticket.", ephemeral=True)       
        
        class FinalConfirmation(discord.ui.View):
            def __init__(self, bot: commands.Bot, open_user: discord.User, claim_user, ticket_type):
                super().__init__(timeout=None)
                self.bot = bot
                self.open_user = open_user
                self.claim_user = claim_user
                self.ticket_type = ticket_type

            @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green, custom_id="ticket:confirm")
            async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
                if not interaction.message:
                    return
                og_embed = interaction.message.embeds[0]
                new_embed = discord.Embed(
                    description=f"This ticket will be closing <t:{int(time.time()) + 15}:R>.",
                    color=og_embed.color
                )
                await interaction.message.edit(embed=new_embed, view=None)
                await asyncio.sleep(15)

                messages = []

                assert interaction.channel
                assert type(interaction.channel) is discord.TextChannel
                async for msg in interaction.channel.history(limit=None, oldest_first=True):
                    messages.append({
                        "author": str(msg.author),
                        "date": msg.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                        "content": msg.content
                    })

                lines = [f"[{m['date']}] {m['author']}: {m['content']}" for m in messages]
                text_data = "\n".join(lines)
                file_data = io.BytesIO(text_data.encode())

                log_embed = discord.Embed(
                    title=interaction.channel.name,
                    description=f"""

**Opened By:** {self.open_user.mention if self.open_user else "*Not Found*"}
**Claimed By:** {self.claim_user.mention if self.claim_user else "*None*"}
**Closed By:** {interaction.user.mention}
""",
                    color=config.colors.DULL_SEAWORTHY
                )

                transcripts_channel = self.bot.get_channel(1406068964739649597)
                assert type(transcripts_channel) is discord.TextChannel
                await transcripts_channel.send(embed=log_embed, file=discord.File(file_data, f"{interaction.channel.name}.txt"))
                await interaction.channel.delete()

            @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red, custom_id="ticket:cancel")
            async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
                if interaction.message:
                    await interaction.message.edit(embed=discord.Embed(description="Action Canceled.", color=discord.Color.light_grey()), view=None)

        confirm_embed = discord.Embed(
            description="Are you sure you want to close this ticket?",
            color=config.colors.WARNING_ORANGE
        )
        view = FinalConfirmation(self.bot, self.open_user, self.claim_user, self.ticket_type)
        await interaction.response.send_message(embed=confirm_embed, view=view)

class OpenTicketView(discord.ui.View):
    def __init__(self, bot: commands.Bot):
        super().__init__(timeout=None)
        self.bot = bot
    
    @discord.ui.button(label="General Support", emoji="🛠️", custom_id="tickets-support")
    async def support_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = ReasonModal("support")
        await interaction.response.send_modal(modal)

        try:
            reason = await asyncio.wait_for(modal.future, timeout=240)
        except asyncio.TimeoutError:
            return await interaction.followup.send("You didn't submit the form in time.", ephemeral=True)  

        assert interaction.guild
        category = interaction.guild.get_channel(1405663620603314316)
        assert type(category) is discord.CategoryChannel
        channel = await category.create_text_channel(f"support-{interaction.user.name[:5]}")
        
        everyone_role = interaction.guild.get_role(1323132334303612928)
        staff_role = interaction.guild.get_role(1404931973251600559)
        assert staff_role
        assert everyone_role
        await channel.set_permissions(everyone_role, view_channel=False)
        await channel.set_permissions(staff_role, view_channel=True, send_messages=True)
        
        embed = discord.Embed(
            title="Support ticket",
            description=f"""
            Hey there {interaction.user.mention}! Please be patient until one of our staff members can assist you. In the meantime, add as much as you can about your inquiry, so we can speed up the process!
            
            ```{reason}```
 
""",
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name="@" + interaction.user.name, icon_url=interaction.user.avatar.url if interaction.user.avatar else None)
        embed.set_footer(text="Seaworthy Services", icon_url=config.images.SEAWORTHY_LOGO)

        view = TicketButtons(self.bot, interaction.user, "support")
        await channel.send(embed=embed, view=view)
        member = interaction.guild.get_member(interaction.user.id)
        if not member:
            return await interaction.response.send_message("There was a problem opening a ticket.\nMEMBER_NOT_FOUND", ephemeral=True)
        await channel.set_permissions(member, view_channel=True, send_messages=True)
        await channel.send(interaction.user.mention, delete_after=1)

    @discord.ui.button(label="Bug Report", emoji="🪲", custom_id="tickets-bug")
    async def bug_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = ReasonModal("bug")
        await interaction.response.send_modal(modal)

        try:
            reason = await asyncio.wait_for(modal.future, timeout=120)
        except asyncio.TimeoutError:
            return await interaction.followup.send("You didn't submit the form in time.", ephemeral=True)  
  
        assert interaction.guild
        category = interaction.guild.get_channel(1405664880446537769)
        assert type(category) is discord.CategoryChannel
        channel = await category.create_text_channel(f"bug-{interaction.user.name[:5]}")
        
        everyone_role = interaction.guild.get_role(1323132334303612928)
        assert everyone_role
        await channel.set_permissions(everyone_role, view_channel=False)
        
        embed = discord.Embed(
            title="Bug Report",
            description=f"""
            Hey there {interaction.user.mention}! One of our developers will be with you shortly. In the meantime, explain as much as you can about the bug. How you found it, if you can replicate it, how much of a problem it may be for the bot's usage,...
            
            ```{reason}```
 
""",
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name="@" + interaction.user.name, icon_url=interaction.user.avatar.url if interaction.user.avatar else None)
        embed.set_footer(text="Seaworthy Services", icon_url=config.images.SEAWORTHY_LOGO)

        view = TicketButtons(self.bot, interaction.user, "bug")
        view = view.remove_item(TicketButtons.claim_ticket)
        await channel.send(embed=embed, view=view)
        member = interaction.guild.get_member(interaction.user.id)
        if not member:
            return await interaction.response.send_message("There was a problem opening a ticket.\nMEMBER_NOT_FOUND", ephemeral=True)
        await channel.set_permissions(member, view_channel=True, send_messages=True)
        await channel.send(interaction.user.mention, delete_after=1)


@discord.app_commands.guilds(discord.Object(id=config.SEAWORTHY_SERVER))
class TicketsGroup(commands.GroupCog, group_name="ticket", group_description="Tickets group for Seaworthy Server (only)"):
    def __init__(self, bot):
        self.bot = bot

    @discord.app_commands.command(name="setup")
    async def setup(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="<:Seaworthy_Icon:1404926598695878808> Seaworthy Support",
            description="""
> If at any time you need help with Seaworthy, open a ticket! Our staff are happy to help you with your issue, from setting up certain features to reporting bugs.
# Subjects
### 🛠️ General Support
> If you have any general questions, server issues, help setting things up, reporting a member, open a general support ticket! When in doubt, use this.
### 🪲 Bug Report
> If you've found a bug or an error, use this! Please provide as many details as possible, so we can fix the issue as quickly as possible.
# Guidelines
> - Please refrain from pinging any staff within your ticket. You may only ping a staff member if your ticket has gone unanswered for 5+ hours.
> - Do not open a ticket and only say "I have a question". It wastes everyone's time. Say as much as you can about why you opened a ticket, this way a staff member can get right into helping you.
> - Do not create troll, empty, or fake tickets.
-# Breaking any of these rules may result in moderation actions being taken.""",
            color=config.colors.GREY
        )
        assert type(interaction.channel) is discord.TextChannel
        view = OpenTicketView(bot=self.bot)
        await interaction.channel.send(embed=embed, view=view)
        
        await interaction.response.send_message("Success", ephemeral=True, delete_after=1)

async def setup(bot: commands.Bot):
    await bot.add_cog(TicketsGroup(bot))
    bot.add_view(OpenTicketView(bot))
    bot.add_view(TicketButtons(bot, None, "support"))
    bot.add_view(TicketButtons(bot, None, "bug"))
    # await bot.tree.sync(guild=discord.Object(id=config.SEAWORTHY_SERVER))