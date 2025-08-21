import discord
import roblox
import time
from discord.ext import commands
from discord import ui

import config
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
            return await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))
        
        player_data = await api_assistance.get_erlc_data("players", api_key)
        if isinstance(player_data, discord.Embed):
            return await interaction.response.send_message(embed=player_data, ephemeral=True)
        elif isinstance(player_data, str):
            return await interaction.response.send_message(player_data, ephemeral=True)

        assert isinstance(player_data, list)

        description = ""
        for user in player_data:
            team = user["Team"]
            username = user["Player"][:user["Player"].rfind(":")] # Removing everything after : (username:userID)
            userID = user["Player"][user["Player"].rfind(":") + 1:]   # Removing everything before ^^ 
            permissions = user["Permission"]
            callsign = user.get("callsign")
            description += f"\n{perm_to_emoji[permissions]} [{username}](https://www.roblox.com/users/{userID}/profile){f" (`{callsign}`)" if callsign else ""} ({team})"
        container = ui.Container(accent_color=config.colors.SEAWORTHY_BLUE)
            
        if not description:
            container.add_item(ui.TextDisplay("There are currently no players in-game."))
            return await interaction.response.send_message(view=ui.LayoutView().add_item(container))
        
        container.add_item(ui.TextDisplay(f"### {len(player_data)} {"Players" if len(player_data) != 1 else "Player"} Found In-Game"))
        container.add_item(ui.Separator())
        
        container.add_item(ui.TextDisplay(description))
        
        await interaction.response.send_message(view=ui.LayoutView().add_item(container))
        
    @discord.app_commands.command(name="info", description="Get general information about the in-game server")
    async def info(self, interaction: discord.Interaction):
        """`/erlc` subcommand for fetching general server information"""
        assert interaction.guild
        api_key: str = await api_assistance.get_api_key(interaction.guild.id)
        if api_key.startswith("error"):
            return await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))      
    
        server_info = await api_assistance.get_erlc_data("", api_key)
        if isinstance(server_info, discord.Embed):
            return await interaction.response.send_message(embed=server_info, ephemeral=True)
        elif isinstance(server_info, str):
            return await interaction.response.send_message(server_info, ephemeral=True)
        queue_info = await api_assistance.get_erlc_data("queue", api_key)
        if isinstance(queue_info, discord.Embed):
            return await interaction.response.send_message(embed=queue_info, ephemeral=True)
        elif isinstance(queue_info, str):
            return await interaction.response.send_message(queue_info, ephemeral=True)        

        assert isinstance(server_info, dict)
        owner_id = server_info["OwnerId"]
        client = roblox.Client()
        owner_user = await client.get_user(owner_id)
        join_key = server_info["JoinKey"]
        if server_info["TeamBalance"]:
            team_balance = "Team Balance is **enabled**"
        else:
            team_balance = "Team Balance is **disabled**"

        co_owners = []
        for userID in server_info["CoOwnerIds"]:
            user = await client.get_user(userID)
            co_owners.append(f"[{user.name}](https://www.roblox.com/users/{userID}/profile)")

        button = ui.Button(label="Join Server", emoji="<:Link:1403858484935786538>", url=f"https://policeroleplay.community/join/{join_key}")

        container = ui.Container(accent_color=config.colors.SEAWORTHY_BLUE)
        container.add_item(ui.TextDisplay(f"### {server_info["Name"]} Server Information"))
        container.add_item(ui.Separator())
        container.add_item(
            ui.TextDisplay(f"""
> - Named [**{server_info["Name"]}**](https://policeroleplay.community/join/{join_key}), with join code `{join_key}`.
> - Owned by [{owner_user.name}](https://www.roblox.com/users/{owner_id}/profile){f" (Co-Owners - {", ".join(co_owners)})" if co_owners else ""}
> - {server_info["CurrentPlayers"]}/{server_info["MaxPlayers"]} Players ({len(queue_info)} in queue)
> - {team_balance}
""")
            )

        layout = ui.LayoutView()
        layout.add_item(container)
        layout.add_item(ui.ActionRow(button))

        await interaction.response.send_message(view=layout)

    @discord.app_commands.command(name="cmdlogs", description="Get the past 15 commands used in-game!")
    @discord.app_commands.describe(user="Search for commands that a certain user used.", past="How many commands we should show. ⚠️There is a character limit within embeds.⚠️")
    async def command_logs(self, interaction: discord.Interaction, user: str | None = None, past: int = 15):
        """`/erlc` subcommand for getting most recent commands in-game"""

        assert interaction.guild
        api_key = await api_assistance.get_api_key(interaction.guild.id)
        if api_key.startswith("error"):
            await interaction.response.send_message(embed=config.unknown_error_message(api_key.removeprefix("error - ")))
            return  

        logs = await api_assistance.get_erlc_data("commandlogs", api_key)
        if isinstance(logs, discord.Embed):
            await interaction.response.send_message(embed=logs, ephemeral=True)
        elif isinstance(logs, str):
            await interaction.response.send_message(logs, ephemeral=True)

        assert type(logs) is list
        
        if past > len(logs):  # to avoid "list index out of range" 
            past = len(logs)
        
        description = ""
        total_amt = 0
        for i in range(past):
            username = logs[i]["Player"][:logs[i]["Player"].rfind(":")]
            if (user and user == username) or not user:  
                timestamp = logs[i]["Timestamp"]
                if timestamp < (int(time.time()) - 86400):
                    break  # if commands are older than a day, stop
                
                userID = logs[i]["Player"][logs[i]["Player"].rfind(":") + 1:]
                command = logs[i]["Command"]
                
                description += f"> - [{username}](https://www.roblox.com/users/{userID}/profile) used the command `{command}` - <t:{timestamp}:R> (<t:{timestamp}:T>)\n"
                total_amt += 1
        
        if len(description) > 4000:
            return await interaction.response.send_message(embed=config.known_error_message("Embed character limit reached"), ephemeral=True)
        
        embed = discord.Embed(
            title="In-Game Command Logs",
            description=description,
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url if interaction.guild.icon else None)

        if not user:
            user = "everyone"
        footer = f"Showing the past {total_amt} commands used by {user}."
        
        embed.set_footer(text=footer)

        await interaction.response.send_message(embed=embed, ephemeral=(total_amt > 20))
            
        
    @players.error
    @info.error
    @command_logs.error
    async def on_error(self, interaction, error):
        if isinstance(error, discord.app_commands.CheckFailure):
            pass
        else:
            await interaction.response.send_message(embed=config.unknown_error_message(f"erlc subcommand\n{error}"), ephemeral=True)
async def setup(bot):
    await bot.add_cog(erlcGroup())