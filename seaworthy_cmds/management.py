import discord
import config
from discord.ext import commands

class ManagementCog(commands.Cog):
    """Cog in charge of `/load`, `/unload`, `/reload` (Devs only)"""
    def __init__(self, bot):
        self.bot: commands.Bot = bot

    async def extension_autocomplete(self, interaction: discord.Interaction, current: str):
        """
        Function for Discord's command autocomplete options
        
        :param `discord.Interaction` interaction: Command interaction, required for the autocomplete functionality
        :param `str` current: What the user currently has typed in the input
        
        :return `list`: List of options that are choosable by the user
        """
        return [
            discord.app_commands.Choice(name=ext.replace("cogs.", ""), value=ext.replace("cogs.", ""))
            for ext in self.bot.extensions
            if ext.startswith("cogs.") and current.lower() in ext.lower()
        ]

    @discord.app_commands.guilds(discord.Object(id=config.SEAWORTHY_SERVER))
    @discord.app_commands.command(name="load", description="Load any command globally (devs only).")
    async def load(self, interaction: discord.Interaction, extension: str, cog: bool = True, seaworthy: bool = False):
        """
        Load any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        if interaction.user.id != 995686080030445578:
            return
        try:
            if cog and seaworthy:
                await interaction.response.send_message("Choose either cog *or* seaworthy, not both silly", delete_after=2)
            elif cog:
                await self.bot.load_extension(f"cogs.{extension}")
            elif seaworthy:
                await self.bot.load_extension(f"seaworthy_cmds.{extension}")
                
            else:
                await self.bot.load_extension(f"{extension}")

            await interaction.response.send_message(f"Cog \"{extension}\" loaded successfully.", ephemeral=True, delete_after=1)
            await self.bot.tree.sync()
        except commands.ExtensionAlreadyLoaded:
            await interaction.response.send_message(f"Cog \"{extension}\" is already loaded", ephemeral=True)
        except commands.ExtensionNotFound:
            await interaction.response.send_message(f"Cog \"{extension}\" not found.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"Error reloading \"{extension}\": ```{e}```", ephemeral=True)

    @discord.app_commands.guilds(discord.Object(id=config.SEAWORTHY_SERVER))
    @discord.app_commands.command(name="unload")
    @discord.app_commands.autocomplete(extension=extension_autocomplete)
    async def unload(self, interaction: discord.Interaction, extension: str, cog: bool = True, seaworthy: bool = False):
        """
        Unload any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        if interaction.user.id != 995686080030445578:
            return
        if extension == "management" or extension == "seaworthy_cmds.management":
            return await interaction.response.send_message("You are not allowed to unload this cog!", ephemeral=True)
            
        try:
            if cog and seaworthy:
                await interaction.response.send_message("Choose either cog *or* seaworthy, not both silly", delete_after=2)
            elif cog:
                await self.bot.unload_extension(f"cogs.{extension}")
            elif seaworthy:
                await self.bot.unload_extension(f"seaworthy_cmds.{extension}")
            else:
                await self.bot.unload_extension(f"{extension}")

            await interaction.response.send_message(f"Cog \"{extension}\" unloaded successfully.", ephemeral=True, delete_after=1)
            await self.bot.tree.sync()
        except commands.ExtensionNotLoaded:
            await interaction.response.send_message(f"Cog \"{extension}\" is not loaded.", ephemeral=True)
        except commands.ExtensionNotFound:
            await interaction.response.send_message(f"Cog \"{extension}\" not found.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"Error reloading \"{extension}\": ```{e}```", ephemeral=True)

    @discord.app_commands.guilds(discord.Object(id=config.SEAWORTHY_SERVER))
    @discord.app_commands.command(name="reload")
    @discord.app_commands.autocomplete(extension=extension_autocomplete)
    async def reload(self, interaction: discord.Interaction, extension: str, cog: bool = True, seaworthy: bool = False):
        """
        Reload any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        if interaction.user.id != 995686080030445578:
            return
        
        try:
            if cog and seaworthy:
                await interaction.response.send_message("Choose either cog *or* seaworthy, not both silly", delete_after=2)
            elif cog:
                await self.bot.reload_extension(f"cogs.{extension}")
            elif seaworthy:
                await self.bot.reload_extension(f"seaworthy_cmds.{extension}")
            else:
                await self.bot.reload_extension(f"{extension}")
            
            await interaction.response.send_message(f"Cog \"{extension}\" reloaded successfully.", ephemeral=True, delete_after=1)
        except commands.ExtensionNotLoaded:
            await interaction.response.send_message(f"Cog \"{extension}\" is not loaded.", ephemeral=True)
        except commands.ExtensionNotFound:
            await interaction.response.send_message(f"Cog \"{extension}\" not found.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"Error reloading \"{extension}\": ```{e}```", ephemeral=True)


async def setup(bot):
    await bot.add_cog(ManagementCog(bot))
    # await bot.tree.sync(guild=discord.Object(id=config.SEAWORTHY_SERVER))
