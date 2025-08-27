import re

import discord
from discord.ext import commands

import config
from clients.prc_api import RequestError
from main import Bot

main_embed = discord.Embed(
    title="Seaworthy Setup",
    description="""
> Thank you for choosing __Seaworthy Services!__ Seaworthy is a bot designed for assistance, to ensure your experiences on both Discord and ER:LC are the best they can be. \
    The following pages will allow you to change anything and everything you need, so you can use Seaworthy to its fullest potential, how you want.

> Click ">" below once your ready, or skip to a specific page by clicking "Pages"!
    """,
    color=config.colors.SEAWORTHY_BLUE
        )
erlc_embed = discord.Embed(
    title="ER:LC Integration",
    description="""
> With our ER:LC Integration you'll be able to run commands with ease, view all sorts of in-game information, and much more.
### Settings 
- In-Game Server: `None`
- Staff Team Role: `None`
-# Users with this role will be able to run all `/erlc` related commands.
- Administrator Role: `None`
-# Users with this role will be able to use admin level commands with `/erlc command` (mod, unmod, ban, unban, weather).
- Co-owner Role: `None`
-# Users with this role will be able to use co-owner level commands with `/erlc command` (admin, unadmin).
""",
    color=config.colors.DULL_SEAWORTHY
        )
erlc_embed.set_footer(text="Make sure to save your settings before changing pages!")
giveaway_embed = discord.Embed(title="gw", description="smth")

async def update_data(bot: Bot, embed: discord.Embed, guild_id: int, interaction: discord.Interaction) -> discord.Embed:
    """
    Update a discord.Embed to have the saved data instead of `None` 
    
    :param `discord.Embed` embed: The embed to update
    :param `int` guild_id: Guild ID of the guild to fetch data for
    :param `discord.Interaction` interaction: Default discord interaction
    
    :return `discord.Embed`: The updated embed
    """
    new_embed = embed
    if embed.title == "ER:LC Integration":
        view = page_to__["erlc"][1]
        erlc_data = await bot.db.get_guild_settings(guild_id, "erlc_settings")
        api_data = await bot.db.get_guild_settings(guild_id, "api_keys")
        if erlc_data and api_data:
            assert interaction.guild
            staff_role = interaction.guild.get_role(erlc_data["staff_role"])
            admin_role = interaction.guild.get_role(erlc_data["admin_role"])
            co_role = interaction.guild.get_role(erlc_data["co_role"])
            server_name = erlc_data["server_name"]

            view.staff_role = staff_role
            view.admin_role = admin_role
            view.co_role = co_role
            view.api_key = api_data["erlc_api"]
            view.server_name = server_name

            if not new_embed.description:
                return config.unknown_error_message("Data Not Found") # Never going to happen, just to ignore "None" errors

            new_embed.description = re.sub("- Staff Team Role:.*", f"- Staff Team Role: {staff_role.mention if staff_role else "Unable to retrieve saved role"}", new_embed.description)
            new_embed.description = re.sub("- Administrator Role:.*", f"- Administrator Role: {admin_role.mention if admin_role else "Unable to retrieve saved role"}", new_embed.description)
            new_embed.description = re.sub("- Co-owner Role:.*", f"- Co-owner Role: {co_role.mention if co_role else "Unable to retrieve saved role"}", new_embed.description)
            new_embed.description = re.sub("- In-Game Server:.*", f"- In-Game Server: **{server_name}**", new_embed.description)
        else:
            view.staff_role = view.admin_role = view.co_role = view.api_key = view.server_name = None

    return new_embed

class CombinedView(discord.ui.View):
    """Combining two `discord.ui.View`s, usually the navigaion buttons and the settings for a specific page"""
    def __init__(self, nav_view, content_view: discord.ui.View | None = None):
        super().__init__()
        for item in nav_view.children:
            self.add_item(item)
        if content_view:
            for item in content_view.children:
                self.add_item(item)
class ERLCConfiguration(discord.ui.View):
    """Config view for the ER:LC settings embed"""
    def __init__(self, bot: Bot):
        super().__init__()
        self.api_key: str             | None = None
        self.staff_role: discord.Role | None = None
        self.admin_role: discord.Role | None = None
        self.co_role: discord.Role    | None = None
        self.server_name: str         | None = None
        self.bot = bot

    @discord.ui.select(
        options=[
            discord.SelectOption(label="Staff Team Roles", value="staff_roles", emoji="<:Moderator:1403840654206832650>"),
            discord.SelectOption(label="Link In-Game Server", value="api_key", emoji="<:Link:1403858484935786538>"),
            discord.SelectOption(label="Unlink Server", value="unlink", emoji="<:BrokenLink:1403853798593527840>"),
            discord.SelectOption(label="Save Data", value="save", emoji="<:save:1403916603665682572>")
        ],
        row=0
    )
    async def select_callback(self, interaction1: discord.Interaction, select: discord.ui.Select):
        """
        After the user selects an option from the SelectMenu attached to the embed
        
        :param `discord.Interaction` interaction1: Interaction when the user selects the embed ("origional")
        :param `discord.ui.Select` select: Used to get the option the user selected
        """
        value = select.values[0]

        if value == "staff_roles":
            await interaction1.response.edit_message() # De-select the option in the menu

            class StaffRolesView(discord.ui.View):
                """View for selecting staff roles"""
                def __init__(self, parent: "ERLCConfiguration"):
                    super().__init__()
                    self.parent = parent

                @discord.ui.select(cls=discord.ui.RoleSelect, placeholder="Staff Team Role")
                async def staff_role_select(self, interaction: discord.Interaction, select: discord.ui.RoleSelect):
                    """Staff role select option"""
                    self.parent.staff_role = select.values[0]

                    assert interaction1.message
                    new_embed = interaction1.message.embeds[0]
                    assert new_embed.description
                    new_embed.description = re.sub("- Staff Team Role:.*", f"- Staff Team Role: {self.parent.staff_role.mention}", new_embed.description)

                    await interaction1.message.edit(embed=new_embed)
                    await interaction.response.defer()
                    return

                @discord.ui.select(cls=discord.ui.RoleSelect, placeholder="Admin Role")
                async def admin_role_select(self, interaction: discord.Interaction, select: discord.ui.RoleSelect):
                    """Admin role select option"""
                    self.parent.admin_role = select.values[0]

                    assert interaction1.message
                    new_embed = interaction1.message.embeds[0]
                    assert new_embed.description
                    new_embed.description = re.sub("- Administrator Role:.*", f"- Administrator Role: {self.parent.admin_role.mention}", new_embed.description)

                    await interaction1.message.edit(embed=new_embed)
                    await interaction.response.defer()
                    return

                @discord.ui.select(cls=discord.ui.RoleSelect, placeholder="Co-Owner Role")
                async def co_role_select(self, interaction: discord.Interaction, select: discord.ui.RoleSelect):
                    """Co-Owner role select option"""
                    self.parent.co_role = select.values[0]

                    assert interaction1.message
                    new_embed = interaction1.message.embeds[0]
                    assert new_embed.description
                    new_embed.description = re.sub("- Co-owner Role:.*", f"- Co-owner Role: {self.parent.co_role.mention}", new_embed.description)
                    
                    await interaction1.message.edit(embed=new_embed)
                    await interaction.response.defer()
                    return
    
            await interaction1.followup.send(view=StaffRolesView(self), ephemeral=True)
        
        elif value == "api_key":
            class APIKeyModal(discord.ui.Modal, title="PRC API Private Server Key"):
                """Modal for inputting the API Key"""
                def __init__(self, parent: "ERLCConfiguration"):
                    super().__init__()
                    self.parent = parent

                api_key_value = discord.ui.TextInput(label="API Key")

                async def on_submit(self, interaction: discord.Interaction):
                    await interaction.response.defer(ephemeral=True, thinking=True)

                    data = await self.parent.bot.prc_api.get_server_status(str(self.api_key_value))
                    
                    if isinstance(data, RequestError):
                        if data.message == "Invalid API Key":
                            return await interaction.followup.send("I wasn't able to find a server with that API key. It might be banned, expired, or simply invalid!", ephemeral=True)
                        return await interaction.followup.send(embed=data.unknown_error(), ephemeral=True)

                    self.parent.api_key = str(self.api_key_value)
                    self.parent.server_name = data.server_name
                    owner = await self.parent.bot.roblox.get_user(data.owner_id)

                    assert interaction.message
                    new_embed = interaction.message.embeds[0]
                    assert new_embed.description
                    new_embed.description = re.sub(
                        "- In-Game Server:.*",
                        f"- In-Game Server: **{self.parent.server_name}**, by [{owner.name}](https://www.roblox.com/users/{data.owner_id}/profile)",
                        new_embed.description
                        )

                    await interaction.message.edit(embed=new_embed)

                    thinking = await interaction.original_response()
                    await thinking.delete()
                    return

            await interaction1.response.send_modal(APIKeyModal(self))

        elif value == "unlink":
            await interaction1.response.edit_message() # De-select the option in the menu
            class UnlinkConfirmation(discord.ui.View):
                """Unlinking a guild from Seaworthy, removing it from the database"""
                def __init__(self, parent: "ERLCConfiguration"):
                    super().__init__()
                    self.parent = parent
                @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green)
                async def unlink_confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
                    assert interaction.guild
                    await self.parent.bot.db.remove_guild_settings(interaction.guild.id, "erlc_settings")

                    self.parent.api_key = self.parent.staff_role = self.parent.admin_role = self.parent.co_role = self.parent.server_name = None
                    if interaction1.message:
                        await interaction1.message.edit(embed=erlc_embed)

                    response = await interaction1.original_response()
                    await response.edit(content="We've successfully unlinked and removed your server from our database.", view=None)
                    return
            
            assert interaction1.guild
            info = await self.bot.db.get_guild_settings(interaction1.guild.id, "erlc_settings")
            if not info:
                return await interaction1.followup.send("I didn't find anything in my database... It seems like your Discord an In-Game server aren't currently linked!", ephemeral=True)

            view = UnlinkConfirmation(self)
            await interaction1.followup.send("Are you sure you want to unlink the in-game server with your Discord server?", view=view, ephemeral=True)
    
        elif value == "save":
            await interaction1.response.edit_message() # De-select the option in the menu
            if self.staff_role and self.admin_role and self.co_role and self.api_key:
                assert interaction1.guild
                erlc_save_data = {
                    "staff_role": self.staff_role.id,
                    "admin_role": self.admin_role.id,
                    "co_role": self.co_role.id,
                    "server_name": self.server_name
                }
                api_save_data = {
                    "erlc_api": str(self.api_key)
                }
                await self.bot.db.update_guild_settings(interaction1.guild.id, "erlc_settings", erlc_save_data)
                await self.bot.db.update_guild_settings(interaction1.guild.id, "api_keys", api_save_data)
                
                await interaction1.followup.send("Successfully saved!", ephemeral=True)
            else:
                return await interaction1.followup.send("You haven't filled out all the required fields to save!", ephemeral=True)

class RegisterGuild(discord.ui.View):
    """Only shows when a guild has not been registered in servers.json, making sure they register within our systems"""
    def __init__(self, bot: Bot):
        super().__init__()
        self.bot = bot

    @discord.ui.button(label="⎯⎯⎯⎯⎯", style=discord.ButtonStyle.grey, disabled=True, row=0) # Seperator button
    async def nothing_button1(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass

    @discord.ui.button(label="Register", style=discord.ButtonStyle.red, row=0)
    async def register(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Adds the guild ID to servers.json, removes this register view, and enables the nav buttons"""
        assert interaction.guild
        if self.bot.servers.add(interaction.guild.id):
            new_view = PageButtons(self.bot) # New view w/o register button, & next button enabled
            new_view.back.disabled = True
            assert interaction.message
            new_embed = interaction.message.embeds[0]
            assert new_embed.description
            new_embed.set_footer(text=None)
            await interaction.message.edit(embed=new_embed, view=new_view)

            await interaction.response.send_message("Successfully registered your server! Thank you for using **Seaworthy**.", ephemeral=True)
    
    @discord.ui.button(label="⎯⎯⎯⎯⎯", style=discord.ButtonStyle.grey, disabled=True, row=0) # Seperator button
    async def nothing_button2(self, interaction: discord.Interaction, button: discord.ui.Button):
        pass
class PageButtons(discord.ui.View):
    """Navigation buttons"""
    def __init__(self, bot: Bot, current_page="main"):
        super().__init__()
        self.bot = bot
        self.current_page = current_page
        self.back.disabled = (self.current_page == all_pages[0])   # Disable back       if no more pages afterwards
        self.next.disabled = (self.current_page == all_pages[-1])  #           ^^ & next ^^

    @discord.ui.button(label="<", style=discord.ButtonStyle.blurple, row=2)
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Move to the previous embed/page, disabled when on the first page (main menu)"""
        if not interaction.message:
            return
        
        await interaction.response.defer()
        
        prev_page_index = all_pages.index(self.current_page) - 1    # Get the index of previous page
        prev_page_key = all_pages[prev_page_index]
        prev_embed = page_to__[prev_page_key][0]                    # & get the embed with ^^

        assert interaction.guild
        prev_embed = await update_data(self.bot, prev_embed, interaction.guild.id, interaction)

        view = PageButtons(self.bot, current_page=all_pages[prev_page_index])

        nav_view = PageButtons(self.bot, current_page=prev_page_key)
        content_view = page_to__[prev_page_key][1] if len(page_to__[prev_page_key]) > 1 else None
        view = CombinedView(nav_view, content_view)

        await interaction.message.edit(embed=prev_embed, view=view)

    @discord.ui.button(label="Pages", style=discord.ButtonStyle.blurple, row=2)
    async def pages(self, interaction_1: discord.Interaction, button: discord.ui.Button):
        """Instantly skip to a specific page, remove the select message afterwards"""
        class pageMenu(discord.ui.View):
            def __init__(self, bot):
                self.bot = bot
            
            @discord.ui.select(
                placeholder="Select Menu Page...",
                options=[
                    discord.SelectOption(label="Main Menu", value="main", default=(self.current_page == "main"), emoji="<:SeaworthyIcon:1403859788009574521>"),
                    discord.SelectOption(label="ER:LC Integration", value="erlc", default=(self.current_page == "erlc"), emoji="<:Computer:1403857974442725551>")
                ]
            )

            async def select_callback(self, interaction_2: discord.Interaction, select: discord.ui.Select):
                value = select.values[0]
                if interaction_1.message and interaction_2.message:
                    view = PageButtons(self.bot, value)
                    
                    nav_view = PageButtons(self.bot, current_page=value)
                    content_view = page_to__[value][1] if len(page_to__[value]) > 1 else None
                    view = CombinedView(nav_view, content_view)

                    assert interaction_1.guild
                    embed = await update_data(self.bot, page_to__[value][0], interaction_1.guild.id, interaction_1)

                    await interaction_1.message.edit(embed=embed, view=view)
                    
                    ephemeral_msg = await interaction_1.original_response()
                    await ephemeral_msg.delete()

        view = pageMenu(self.bot)
        await interaction_1.response.send_message(view=view, ephemeral=True)

    @discord.ui.button(label=">", style=discord.ButtonStyle.blurple, row=2)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Move to the next embed/page, disabled when on the last page"""
        assert interaction.message
        await interaction.response.defer()

        next_page_index = all_pages.index(self.current_page) + 1    # Get the index of previous page
        next_page_key = all_pages[next_page_index]
        next_embed = page_to__[next_page_key][0]                    # & get the embed with ^^

        assert interaction.guild
        next_embed = await update_data(self.bot, next_embed, interaction.guild.id, interaction)

        nav_view = PageButtons(self.bot, current_page=next_page_key)
        content_view = page_to__[next_page_key][1] if len(page_to__[next_page_key]) > 1 else None
        view = CombinedView(nav_view, content_view)

        await interaction.message.edit(embed=next_embed, view=view)


all_pages = ["main", "erlc", "giveaway"]
page_to__ = {
    "main": [main_embed],
    "erlc": [erlc_embed, None],
    "giveaway": [giveaway_embed]
}
def init_pages(bot: Bot):
    page_to__["erlc"][1] = ERLCConfiguration(bot)


class SetupCog(commands.Cog):
    def __init__(self, bot: Bot):
        self.bot = bot
    
    @discord.app_commands.command(name="setup", description="Setup Seaworthy for your Discord server!")
    @discord.app_commands.checks.has_permissions(manage_guild=True)
    async def setup(self, interaction: discord.Interaction):
        view = PageButtons(self.bot)

        assert interaction.guild
        embed = main_embed.copy()
        assert embed.description
        guilds = self.bot.servers.load()
        if "you've registered" not in embed.description:
            if interaction.guild.id not in guilds:
                embed.set_footer(text="Please make sure you've registered your server by clicking the red \"Register\" button below!")

                view.next.disabled = True
                view.pages.disabled = True

                register_guild = RegisterGuild(self.bot)
                for item in register_guild.children:
                    view.add_item(item)

        await interaction.response.send_message(embed=embed, view=view)

    @setup.error
    async def on_setup_error(self, interaction: discord.Interaction, error):
        if isinstance(error, discord.app_commands.MissingPermissions):
            await interaction.response.send_message("You are missing the required permissions to run this command!", ephemeral=True)
            return
        else:
            await interaction.response.send_message(embed=config.unknown_error_message(error), ephemeral=True)
            return

async def setup(bot):
    init_pages(bot)
    await bot.add_cog(SetupCog(bot))