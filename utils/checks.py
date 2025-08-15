import aiosqlite
import discord

import config
import storage.db_assistance

def guild_check():
    """
    Checks to make sure a guild ID (via interaction) is in servers.json
    
    *Used as a decorator before defining a function*
    
    :raises GuildNotAllowed: If the guild ID is not found in servers.json / they haven't registered yet
    :return True: If the guild ID is in servers.json / they've registered
    """
    def predicate(interaction):
        ALLOWED_GUILDS = set(storage.db_assistance.load_guilds())
        if interaction.guild_id not in ALLOWED_GUILDS:
            raise GuildNotAllowed
        return True

    return discord.app_commands.check(predicate)
async def guild_error_message(interaction: discord.Interaction):
    """
    Automatically sends the GuildNotAllowed error embed to the user
    
    :param `discord.Interaction` interaction: The command interaction, used to send the message
    """
    
    if not interaction.guild: 
        return

    member = interaction.guild.get_member(interaction.user.id)  # Already a Member in guild context
    if member and member.guild_permissions.manage_guild:
        await interaction.response.send_message(
            embed=discord.Embed(
                description="You have not setup the server yet! Run the </setup:1401248221438677052> command to start using the bot to its full potential!",
                color=config.colors.ERROR_RED
            ),
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            embed=discord.Embed(
                description="This server hasn't been set up yet, ask someone with __Manage Server__ permissions to run the `/setup` command!",
                color=config.colors.ERROR_RED
            ), 
            ephemeral=True
        )
class GuildNotAllowed(discord.app_commands.AppCommandError):
    """Raised when a command is used but the guild hasn't been registered yet"""
    pass

async def erlc_check(interaction: discord.Interaction) -> bool:
    """
    Checking whether (1) the guild has enabled / saved the ER:LC module and (2) if the user running the command has the proper staff role
    
    :param `discord.Interaction` interaction: _description_
    
    :return `bool`: _description_
    """
    if not interaction.guild:
        await interaction.response.send_message("This command must be used in a guild!", ephemeral=True)
        return False 

    ALLOWED_GUILDS = set(storage.db_assistance.load_guilds())
    if interaction.guild_id not in ALLOWED_GUILDS:
        await guild_error_message(interaction)
        return False

    assert interaction.command
    if interaction.command.name == "info":  # Anyone can use the `/erlc info` command
        return True
    async with aiosqlite.connect(config.DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT staff_role FROM erlc_settings WHERE guild_id = ?", (interaction.guild.id,)) as cursor:
            row = await cursor.fetchone()

            if not row:
                await interaction.response.send_message(embed=config.module_not_setup("ER:LC"), ephemeral=True)
                return False

            member = interaction.guild.get_member(interaction.user.id)
            if not member:
                await interaction.response.send_message(embed=config.unknown_error_message("Not a member"), ephemeral=True)
                return False

            if not any(r.id == row["staff_role"] for r in member.roles):
                await interaction.response.send_message("You don't have the required role to use this command!", ephemeral=True)
                return False
            return True