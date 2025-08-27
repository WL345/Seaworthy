import discord

SEAWORTHY_SERVER = 1323132334303612928
GUILDS_PATH = "storage/servers.json"
PRC_API_LINK = "https://api.policeroleplay.community/v1/server"


def unknown_error_message(e: str) -> discord.Embed:
    """
    Returns an "unknown error" embed
    
    :param `Error` e: The error that occured
    
    :return `discord.Embed`:
    """
    error_embed = discord.Embed(
        title="How did we get here?",
        description=f"An unknown error occurred: ```{e}```",
        color=colors.ERROR_RED
    )
    error_embed.set_footer(text="If you believe this is a bug, or it continues unexpectedly occuring, please open a bug report within our Discord Server.")
    return error_embed
def known_error_message(msg: str) -> discord.Embed:
    """
    Returns a "known error" embed
    
    :param `str` msg: The known error message
    
    :return `discord.Embed`:
    """
    error_embed = discord.Embed(
        title="An error occured",
        description=f"`{msg}`",
        color=colors.ERROR_RED
    )
    error_embed.set_footer(text="This is a *known* error, please do not report it.")
    return error_embed
def module_not_setup(mod: str) -> discord.Embed:
    """
    Automated embed generator for when a module hasn't been setup / saved with `/setup`
    
    :param `str` mod: The requested module that's not setup
    
    :return `discord.Embed`:
    """
    return discord.Embed(
        title="Module Not Setup",
        description=f"The `{mod}` module has not been setup yet, ask someone with __Manage Server__ permissions to set it up with </setup:1401248221438677052>!",
        color=colors.ERROR_RED
    )

class Colors:
    """Any color you might need, saved for ease of access!"""
    RED = discord.Color.from_str("#FF0000")
    ERROR_RED = discord.Color.from_str("#8D0000")
    WARNING_ORANGE = discord.Color.from_str("#FF5F15")
    ORANGE = discord.Color.from_str("#FFA500")
    GREY = discord.Color.from_str("#3A3B3C")
    GREEN = discord.Color.from_str("#07b431")
    YELLOW = discord.Color.from_str("#dfda2b")
    LIGHT_GREEN = discord.Color.from_str("#58f888")
    LIGHT_BLUE = discord.Color.from_str("#4ba4e0")
    BLUE = discord.Color.from_str("#081cb4")
    SEAWORTHY_BLUE = discord.Color.from_str("#4c8ab1")
    DULL_SEAWORTHY = discord.Color.from_str("#86aac1")

class Images:
    SEAWORTHY_LOGO = "https://cdn.discordapp.com/icons/1323132334303612928/c84dee2f7c6ea92d306d56b32f057ea8.png?size=512"
    SEAWORTHY_ICON = "https://cdn.discordapp.com/emojis/1403859788009574521"
    SEAWORTHY_ANCHOR = "https://cdn.discordapp.com/emojis/1403859799094857879"
    SEAWORTHY_BANNER = "https://cdn.discordapp.com/attachments/1404929592489279488/1406744457998761984/Seaworthybanner_2.0.png?ex=68a43d1e&is=68a2eb9e&hm=eaa87c907a0e998c9652ffe5959587c11e257fa8133b938ef2fe3d3ff3c6fe82&"
    
colors = Colors()
images = Images()