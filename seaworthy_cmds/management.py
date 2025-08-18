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
    @discord.app_commands.command(name="load")
    async def load(self, interaction: discord.Interaction, extension: str, cog: bool = True):
        """
        Load any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        try:
            if cog:
                await self.bot.load_extension(f"cogs.{extension}")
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
    async def unload(self, interaction: discord.Interaction, extension: str, cog: bool = True):
        """
        Unload any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        if extension == "management":
            await interaction.response.send_message("You are not allowed to unload this cog!", ephemeral=True)
            return

        try:
            if cog:
                await self.bot.unload_extension(f"cogs.{extension}")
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
    async def reload(self, interaction: discord.Interaction, extension: str, cog: bool = True):
        """
        Reload any command extension **globally**, as long as it has an `async setup()` function
        
        :param `discord.Interaction` interaction: Discord command interaction
        :param `str` extension: The extension to load, via a path. Periods (`.`) are used instead of forward slashes (`/`)
        :param `bool` cog: Whether the extension is in the `cogs` folder
        """
        try:
            if cog:
                await self.bot.reload_extension(f"cogs.{extension}")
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
