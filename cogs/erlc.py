import time

import discord
from discord import ui
from discord.ext import commands

import config
from clients.prc_api import RequestError
from main import Bot
from utils import checks

perm_to_emoji = {
    "Normal": "<:Player:1403838800358015147>",
    "Server Moderator": "<:Moderator:1403840654206832650>",
    "Server Administrator": "<:Administrator:1403840940375806004>",
    "Server Owner": "<:Owner:1403840974429622292>"
}

class erlcGroup(commands.GroupCog, group_name="erlc", group_description="Command group for ER:LC functions"):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """Runs for every  `/erlc` command run"""
        if interaction.command:
           return await checks.erlc_check(interaction)
        return True

    @discord.app_commands.command(name="info", description="Get general information about the in-game server")
    async def info(self, interaction: discord.Interaction):
        """`/erlc` subcommand for fetching general server information"""
        assert interaction.guild

        api_key = await self.bot.prc_api.get_api_key(interaction.guild.id)
        if api_key is None:
            return await interaction.response.send_message(embed=config.unknown_error_message("Unable to access API Key"), ephemeral=True)
    
        server_info = await self.bot.prc_api.get_server_status(api_key)
        if isinstance(server_info, RequestError):
            return await interaction.response.send_message(embed=server_info.unknown_error(), ephemeral=True)

        queue_info = await self.bot.prc_api.get_queue(api_key)
        if isinstance(queue_info, RequestError):
            return await interaction.response.send_message(embed=queue_info.unknown_error(), ephemeral=True)

        owner_id = server_info.owner_id
        owner_user = await self.bot.roblox.get_user(server_info.owner_id)
        join_key = server_info.join_key
        if server_info.team_balance_enabled:
            team_balance = "Team Balance is **enabled**"
        else:
            team_balance = "Team Balance is **disabled**"

        co_owners = []
        for userID in server_info.co_owner_ids:
            user = await self.bot.roblox.get_user(userID)
            co_owners.append(f"[{user.name}](https://www.roblox.com/users/{userID}/profile)")

        button = ui.Button(label="Join Server", emoji="<:Link:1403858484935786538>", url=f"https://policeroleplay.community/join/{join_key}")

        embed = discord.Embed(
            title="In-Game Server Information",
            description=f"""
                > - Owned by [{owner_user.name}](https://www.roblox.com/users/{owner_id}/profile){f" (Co-Owners - {co_owners})" if co_owners else ""}
                > - {server_info.active_players}/{server_info.max_players} Players ({len(queue_info)} in queue)
                > - Current server name is [**{server_info.server_name}**](https://policeroleplay.community/join/{join_key}), with join code `{join_key}`.
                > - {team_balance}
                """,
            color=config.colors.SEAWORTHY_BLUE
        )
        embed.set_author(name=interaction.guild.name, icon_url=interaction.guild.icon.url if interaction.guild.icon else "https://cdn.discordapp.com/emojis/1403859788009574521.webp")

        await interaction.response.send_message(embed=embed, view=ui.View().add_item(button))

    @discord.app_commands.command(name="players", description="Get a list of all the players currently in-game!")
    async def players(self, interaction: discord.Interaction):
        """`/erlc` subcommand for fetching all players in game"""
        assert interaction.guild
        api_key = await self.bot.prc_api.get_api_key(interaction.guild.id)
        if api_key is None:
            return await interaction.response.send_message(embed=config.unknown_error_message("Unable to access API Key"), ephemeral=True)
        
        player_data = await self.bot.prc_api.get_players(api_key)
        if isinstance(player_data, RequestError):
            return await interaction.response.send_message(embed=player_data.unknown_error(), ephemeral=True)

        description = ""
        for player in player_data:
            team = player.team
            username = player.username
            userID = player.user_id
            permissions = player.permissions
            callsign = player.callsign
            assert permissions 
            description += f"\n{perm_to_emoji[permissions]} [{username}](https://www.roblox.com/users/{userID}/profile){f" (`{callsign}`)" if callsign else ""} ({team})"
        container = ui.Container(accent_color=config.colors.SEAWORTHY_BLUE)
            
        if not description:
            container.add_item(ui.TextDisplay("There are currently no players in-game."))
            return await interaction.response.send_message(view=ui.LayoutView().add_item(container))
        
        container.add_item(ui.TextDisplay(f"### {len(player_data)} {"Players" if len(player_data) != 1 else "Player"} Found In-Game"))
        container.add_item(ui.Separator())
        
        container.add_item(ui.TextDisplay(description))
        
        await interaction.response.send_message(view=ui.LayoutView().add_item(container))
        
    @discord.app_commands.command(name="cmdlogs", description="Get the past 15 commands used in-game!")
    @discord.app_commands.describe(user="Search for commands that a certain user used.", past="How many commands we should show. ⚠️There is a character limit within embeds.⚠️")
    async def command_logs(self, interaction: discord.Interaction, user: str | None = None, past: int = 15):
        """`/erlc` subcommand for getting most recent commands in-game"""
        assert interaction.guild
        api_key = await self.bot.prc_api.get_api_key(interaction.guild.id)
        if api_key is None:
            return await interaction.response.send_message(embed=config.unknown_error_message("Unable to access API Key"), ephemeral=True)   

        logs = await self.bot.prc_api.get_command_logs(api_key)
        if isinstance(logs, RequestError):
            return await interaction.response.send_message(embed=logs.unknown_error())

        if past > len(logs):
            past = len(logs)
        
        description = ""
        total_amt = 0
        logs.reverse()
        for i in range(past):
            username = logs[i].username
            if (user and user.lower() == username.lower()) or not user:  
                timestamp = logs[i].timestamp
                if timestamp < (int(time.time()) - 86400):
                    break  # if commands are older than a day, stop
                
                userID = logs[i].user_id
                command = logs[i].command
                
                description += f"> - [{username}](https://www.roblox.com/users/{userID}/profile) used the command `{command}` - <t:{timestamp}:R> (<t:{timestamp}:T>)\n"
                total_amt += 1
        
        if len(description) > 4000:
            return await interaction.response.send_message(embed=config.known_error_message("Embed character limit reached."), ephemeral=True)
        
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

        await interaction.response.send_message(embed=embed, ephemeral=(total_amt>20))
            
        
    @players.error
    @info.error
    @command_logs.error
    async def on_error(self, interaction, error):
        if isinstance(error, discord.app_commands.CheckFailure):
            pass
        else:
            await interaction.response.send_message(embed=config.unknown_error_message(f"erlc subcommand\n\n{error}"), ephemeral=True)

async def setup(bot):
    await bot.add_cog(erlcGroup(bot))