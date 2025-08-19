import discord
import roblox
from discord.ext import commands

import config
from storage import db_assistance
from utils import api_assistance, checks

perm_to_emoji = {
    "Normal": "<:Player:1403838800358015147>",
    "Server Moderator": "<:Moderator:1403840654206832650>",
    "Server Administrator": "<:Administrator:1403840940375806004>",
    "Server Owner": "<:Owner:1403840974429622292>"
}

class erlcGroup(commands.GroupCog, group_name="erlc", group_description="Command group for ER:LC functions"):
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Runs for every  `/erlc` command run"""
        if interaction.command:
           return await checks.erlc_check(interaction)
        return True

    @discord.app_commands.command(name="players", description="Get a list of all the players currently in-game!")
    async def players(self, interaction: discord.Interaction):
        """`/erlc` subcommand for fetching all players in game"""
        assert interaction.guild
        api_key: str = await api_assistance.get_api_key(interaction.guild.id)
        if api_key.startswith("error"):
            await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))
            return
        
        player_data = await api_assistance.get_data("players", api_key)
        if isinstance(player_data, discord.Embed):
            await interaction.response.send_message(embed=player_data, ephemeral=True)
        elif isinstance(player_data, str):
            await interaction.response.send_message(player_data, ephemeral=True)

        assert isinstance(player_data, list)

        embed_description = ""
        for user in player_data:
            team = user["Team"]
            username = user["Player"][:user["Player"].rfind(":")] # Removing everything after : (username:userID)
            userID = user["Player"][user["Player"].rfind(":") + 1:]   # Removing everything before ^^ 
            permissions = user["Permission"]
            callsign = user.get("callsign")
            embed_description += f"\n{perm_to_emoji[permissions]} [{username}](https://www.roblox.com/users/{userID}/profile){f" (`{callsign}`)" if callsign else ""} ({team})"
            
        embed = discord.Embed(
            title=f"{len(player_data)} {"Players" if len(player_data) != 1 else "Player"} Found In-Game",
            description=embed_description,
            color=config.colors.SEAWORTHY_BLUE
        )

        db_data = await db_assistance.get_info_DB(interaction.guild.id, "erlc_settings")
        if db_data:
            embed.set_author(name=db_data["server_name"], icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
        
        await interaction.response.send_message(embed=embed)
    
    @discord.app_commands.command(name="info", description="Get general information about the in-game server")
    async def info(self, interaction: discord.Interaction):
        """`/erlc` subcommand for fetching general server information"""
        assert interaction.guild
        api_key: str = await api_assistance.get_api_key(interaction.guild.id)
        if api_key.startswith("error"):
            await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))
            return        
    
        server_info = await api_assistance.get_data("", api_key)
        if isinstance(server_info, discord.Embed):
            await interaction.response.send_message(embed=server_info, ephemeral=True)
        elif isinstance(server_info, str):
            await interaction.response.send_message(server_info, ephemeral=True)
        queue_info = await api_assistance.get_data("queue", api_key)
        if isinstance(queue_info, discord.Embed):
            await interaction.response.send_message(embed=queue_info, ephemeral=True)
        elif isinstance(queue_info, str):
            await interaction.response.send_message(queue_info, ephemeral=True)        

        assert isinstance(server_info, dict)
        owner_id = server_info["OwnerId"]
        owner_user = await roblox.Client().get_user(owner_id)
        join_key = server_info["JoinKey"]
        if server_info["TeamBalance"]:
            team_balance = "Team Balance is **enabled**"
        else:
            team_balance = "Team Balance is **disabled**"

        embed = discord.Embed(
            title="In-Game Server Information",
            description=f"""
                > - Owned by [{owner_user.name}](https://www.roblox.com/users/{owner_id}/profile)
                > - {server_info["CurrentPlayers"]}/{server_info["MaxPlayers"]} Players ({len(queue_info)} in queue)
                > - Current server name is [**{server_info["Name"]}**](https://policeroleplay.community/join/{join_key}), with join code `{join_key}`.
                > - {team_balance}
                """,
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url if interaction.guild.icon else "https://cdn.discordapp.com/emojis/1403859788009574521.webp")

        await interaction.response.send_message(embed=embed)

    @discord.app_commands.command(name="cmdlogs", description="...")
    async def command_logs(self, interaction: discord.Interaction):
        """`/erlc` subcommand for getting most recent commands in-game"""

        assert interaction.guild
        api_key = await api_assistance.get_api_key(interaction.guild.id)
        if api_key.startswith("error"):
            await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))
            return  

        logs = await api_assistance.get_data("commandlogs", api_key)
        if isinstance(logs, discord.Embed):
            await interaction.response.send_message(embed=logs, ephemeral=True)
        elif isinstance(logs, str):
            await interaction.response.send_message(logs, ephemeral=True)

        assert type(logs) is list
        description = ""
        for i in range(30):
            username = logs[i]["Player"][:logs[i]["Player"].rfind(":")]
            userID = logs[i]["Player"][logs[i]["Player"].rfind(":") + 1:]
            command = logs[i]["Command"]
            timestamp = logs[i]["Timestamp"]
            
            description += f"- [{username}](https://www.roblox.com/users/{userID}/profile) used the command `{command}` - <t:{timestamp}:R> (<t:{timestamp}:T>)"
            
        embed = discord.Embed(
            title="In-Game Command Logs",
            description=description,
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url if interaction.guild.icon else None)

        
    @players.error
    @info.error
    @command_logs.error
    async def on_error(self, interaction, error):
        if isinstance(error, discord.app_commands.CheckFailure):
            pass
        else:
            await interaction.response.send_message(embed=config.unknown_error_message(f"erlc subcommand\n{error}"))
async def setup(bot):
    await bot.add_cog(erlcGroup())