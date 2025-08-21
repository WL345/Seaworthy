import datetime

import discord
import roblox
from discord import Interaction, app_commands, ui
from discord.ext import commands

import config
from utils import checks

# Discord flags -> Emoji
badge_to_emoji = {
    "staff": "<:DiscordStaff:1400489255356207154>",
    "partner": "<:Partner:1400494911152849037>",
    "hypesquad": "<:HypesquadEvent:1400495044393173114>",
    "bug_hunter": "<:BugHunter:1400494943914688683>",
    "hypesquad_bravery": "<:HypesquadBravery:1400495115973431398>",
    "hypesquad_brilliance": "<:HypesquadBrilliance:1400495160651153428>",
    "hypesquad_balance": "<:HypesquadBalance:1400495074047033428>",
    "early_supporter": "<:EarlySupporter:1400495011640115293>",
    "team_user": "",
    "system": "",
    "spammer": "",
    "bug_hunter_level_2": "<:BugHunterGolden:1400494971689373900>",
    "verified_bot": "<:VerifiedBot:1400550027356803174>",
    "early_verified_bot_developer": "<:EarlyDeveloper:1400494860808618215>",
    "verified_bot_developer": "<:EarlyDeveloper:1400494860808618215>",
    "discord_certified_moderator": "<:ModeratorProgramsAlumni:1404847975003455702>",
    "active_developer": "<:ActiveDeveloper:1400494806312026133>"
}


class WhoisCog(commands.GroupCog, group_name="whois", group_description="Who-is command grouping (get information about Discord & Roblox users)"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="discord", description="Lookup a Discord user")
    @checks.guild_check()
    @app_commands.describe(user="The Discord user to lookup (must be in the server).", id="The Discord user ID to lookup")
    async def discord(self, interaction: Interaction, user: discord.User = None, id: str = None): # type: ignore
        async def view_images(interaction: discord.Interaction):
            view = ui.LayoutView()
            view.add_item(media_gallery)
            await interaction.response.send_message(view=view, ephemeral=True)
        try:  
            """`/whois` subcommand, getting a discord user via ID or user mention (in server)"""
            
            if user and id:  # Both ID and user provided
                await interaction.response.send_message("You must provide a user ID *or* a user mention, not both!", ephemeral=True)
                return
            elif not user and not id: # Neither ID nor user provided 
                user = interaction.user
            elif id: # ID was provided, turn it into a user
                try:
                    user_id = int(id)
                except ValueError:
                    await interaction.response.send_message("Invalid user ID format.", ephemeral=True)
                    return
                try: 
                    user = await self.bot.fetch_user(user_id)
                except discord.NotFound:
                    await interaction.response.send_message(f"I wasn't able to find a user with the ID `{user_id}`.", ephemeral=True)
                    return
            else: # user was provided
                user = await self.bot.fetch_user(user.id)
            
            container = ui.Container()
            media_gallery = ui.MediaGallery()
            view_imgaes_button = ui.Button(label="View All Images")
            view_imgaes_button.callback = view_images
            
            userFlags = [badge_to_emoji[flag.name] + " " + flag.name.replace("_", " ").title()  #   Adding spaces, capitilizing, & adding emojis
                        for flag in user.public_flags.all()]
            if user.bot:
                userFlags.append("<:DiscordBot:1400494642600083456> Discord Bot")
                discriminator = f"#{user.discriminator}"
            else:
                discriminator = ""

            if user.id == 1398650305041928405:
                userFlags.append("<:SeaworthyIcon:1403859788009574521> Seaworthy")
            if user.id in (self.bot.owner_ids or []):
                userFlags.append("\n<:SeaworthyIcon:1403859788009574521> Seaworthy Developer")
            if user.id == self.bot.owner_id:
                userFlags.append(":wink: Seaworthy CEO")
            for index, flag in enumerate(userFlags):
                userFlags[index] = flag.replace("Discord Certified Moderator", "Moderator Programs Alumni")

            badges = "\n".join(userFlags) if userFlags else None

            if user.avatar:
                images = f"[Avatar]({user.avatar.url})"
                media_gallery.add_item(media=user.avatar.url)
            else:
                images = f"[Avatar]({user.default_avatar.url})"
                media_gallery.add_item(media=user.default_avatar.url)
                media_gallery.add_item(media=user.default_avatar.url)

            if user.banner:
                banner = user.banner.url
                media_gallery.add_item(media=banner)
                images += f"\n[Banner]({banner})"
            elif user.accent_color:
                banner = f"https://singlecolorimage.com/get/{user.accent_color.value:06x}/680x240" # API to "host" solid color images for banners
                images += f"\n[Banner (Solid Color)]({banner})"
                media_gallery.add_item(media=banner)
            else:
                banner = None


            if interaction.guild and user in interaction.guild.members: # if the user is in the server
                member = interaction.guild.get_member(user.id)
                if member is None: # mostly to remove "member is None" errors - shouldn't actually trigger
                    await interaction.response.send_message(embed=config.unknown_error_message("Member not found"), ephemeral=True)
                    return

                roles = []
                for role in member.roles:
                    if role.name == "@everyone":
                        continue
                    roles.append(role.mention)
                roles.reverse() # Top roles first
                role_count = len(roles)
                if roles:
                    container.accent_color = member.color
                    roles = " ".join(roles)
                else:
                    container.accent_color = config.colors.SEAWORTHY_BLUE
                    roles = None

                if member.guild_avatar:
                    images += f"\n[Display Avatar]({member.guild_avatar.url})"
                    media_gallery.add_item(media=member.guild_avatar.url)
                if member.guild_banner:
                    images += f"\n[Banner]({member.guild_banner.url})"
                    media_gallery.add_item(media=member.guild_banner.url)
                if member.avatar_decoration:
                    images += f"\n[Avatar Decoration]({member.avatar_decoration.url})"
                    media_gallery.add_item(media=member.avatar_decoration.url)

                activities = []
                thought = ""
                for activity in member.activities:
                    if isinstance(activity, discord.Game):
                        activities.append(f"> - Playing **{activity.name}**")
                    elif isinstance(activity, discord.Streaming):
                        activities.append(f"> - Streaming **{activity.name}** on {activity.platform} ({activity.url})")
                    elif isinstance(activity, discord.Spotify):
                        activities.append(
                            f"> - Listening to **{activity.title}** by {', '.join(activity.artists)} on "
                            f"[Spotify]({'https://open.spotify.com/track/' + activity.track_id})"
                        )
                    elif isinstance(activity, discord.CustomActivity):
                        if activity.name:
                            thought = f" - \"{activity.name}\""
                            if activity.emoji:
                                thought = f" - \"{activity.emoji} {activity.name}\""
                    elif isinstance(activity, discord.Activity):
                        if activity.type == discord.ActivityType.watching:
                            activities.append(f"> - Watching **{activity.name}**")
                        elif activity.type == discord.ActivityType.listening:
                            activities.append(f"> - Listening to **{activity.name}**")
                        elif activity.type == discord.ActivityType.playing:
                            activities.append(f"> - Playing **{activity.name}**")
                        else:
                            activities.append(f"> - {activity.type.name.title()} **{activity.name}**")
                    else:
                        activities.append(f"> - {str(activity)}")

                activities_text = "\n".join(activities) if activities else None
                
                container.add_item(ui.TextDisplay(f"## Discord User Lookup - @{member.name}"))
                container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

                container.add_item(ui.TextDisplay(f"""
### User Information
**Username:** {member.name}{discriminator}
**Display Name:** {member.display_name}
**Mention:** {member.mention} (`{member.mention}`)
**Joined Discord:** <t:{int(member.created_at.timestamp())}:F> (<t:{int(member.created_at.timestamp())}:R>)
**Joined Server:** {f"<t:{int(member.joined_at.timestamp())}:F> (<t:{int(member.joined_at.timestamp())}:R>)" if member.joined_at else "Unknown"}
**Status:** {str(member.status).replace("dnd", "do not disturb").title()}{thought}
{f"Booster Since <t:{int(member.premium_since.timestamp())}:F> (<t:{int(member.premium_since.timestamp())}:R>)" if member.premium_since else ""}
    """))
                container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

                container.add_item(ui.TextDisplay("### Profile Information"))
                if activities_text:
                    container.add_item(ui.Separator(visible=False))
                    container.add_item(ui.TextDisplay(f"\n**Activities** -\n{activities_text}"))
                if badges:
                    container.add_item(ui.Separator(visible=False))
                    container.add_item(ui.TextDisplay(f"\n**Badges** -\n{badges}")) if badges else None
                container.add_item(ui.Separator(visible=False))
                container.add_item(ui.TextDisplay("**Images/Overlay Affects** -\n"))
                container.add_item(
                    ui.Section(
                        ui.TextDisplay(images),
                        accessory=view_imgaes_button
                        )
                    )
                container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))
                
                container.add_item(ui.TextDisplay(f"### Roles ({role_count}) -\n{roles}")) if roles else None

            else:  # user isn't in server
                if user.avatar_decoration:
                    images += f"\n[Avatar Decoration]({user.avatar_decoration.url})"
                    media_gallery.add_item(media=user.avatar_decoration.url)

                container.add_item(ui.TextDisplay(f"## Discord User Lookup - @{user.name}"))
                container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

                container.add_item(ui.TextDisplay(f"""
### User Information
**Username:** {user.name}{discriminator}
**Display Name:** {user.display_name}
**Mention:** {user.mention} (`{user.mention}`)
**Joined Discord:** <t:{int(user.created_at.timestamp())}:F> (<t:{int(user.created_at.timestamp())}:R>)
"""))
                container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

                container.add_item(ui.TextDisplay("### Profile Information"))
                if badges:
                    container.add_item(ui.Separator(visible=False))
                    container.add_item(ui.TextDisplay(f"\n**Badges** -\n{badges}")) if badges else None
                container.add_item(ui.Separator(visible=False))
                container.add_item(ui.TextDisplay("**Images/Overlay Affects** -\n"))
                container.add_item(
                    ui.Section(
                        ui.TextDisplay(images),
                        accessory=view_imgaes_button
                        )
                    )
                
            await interaction.response.send_message(view=ui.LayoutView().add_item(container), allowed_mentions=discord.AllowedMentions.none())  # containers ping the user if allowed
            
        except Exception as e:
            print(e)
        
    @app_commands.command(name="roblox", description="Lookup a Roblox User")
    @checks.guild_check()
    @app_commands.checks.cooldown(1, 10)
    @app_commands.describe(username="The Roblox username to lookup", id="The Roblox ID to lookup")
    async def roblox(self, interaction: Interaction, username: str = None, id: str = None): # type: ignore
        """`/whois` subcommand, getting a roblox user via ID or username"""
        await interaction.response.defer(thinking=True)

        if username and id:
            await interaction.followup.send("You must provide an ID *or* a username, not both!", ephemeral=True)
            return
        elif not username and not id:
            await interaction.followup.send("I wasn't able to figure out who you wanted to lookup! Please provide either a user ID or a username.", ephemeral=True)
        
        client = roblox.Client()  # setup roblox client to get user info
        if username:
            try:
                user = await client.get_user_by_username(username=username)
            except roblox.UserNotFound:
                await interaction.followup.send(f"I wasn't able to find a user by the name `{username}`!", ephemeral=True)
                return
        elif id:
            try:
                user_id = int(id)
            except ValueError:
                await interaction.followup.send("Invalid ID format.", ephemeral=True)
                return
            try:
                user = await client.get_user(user_id)
            except roblox.UserNotFound:
                await interaction.followup.send(f"I wasn't able to find a user with the ID `{id}`!", ephemeral=True)
                return
        else:
            user = await client.get_user_by_username("wl345", expand=True)  # to stop the pesky "possibly unbound" errors 
        
        if not isinstance(user, roblox.client.User):
            await interaction.followup.send(embed=config.unknown_error_message("type(user) not roblox.client.User"))
            return

        container = ui.Container(accent_color=config.colors.SEAWORTHY_BLUE)

        info = f"""
## Roblox User Lookup - {user.name}
**Username:** [{user.name}](https://www.roblox.com/users/{user.id}/profile)
**Display Name:** {user.display_name}
**ID:** `{user.id}`
**Description:** {user.description or "*None Found*"}
**Account Created:** <t:{int(user.created.timestamp())}:F> (<t:{int(user.created.timestamp())}:R>)
**Banned On Roblox:** {user.is_banned}"""

        ThumbnailProvider = roblox.thumbnails.ThumbnailProvider(shared=client._shared)
        thumbnails: list[roblox.thumbnails.Thumbnail] = await ThumbnailProvider.get_user_avatar_thumbnails(users=[user.id], type=roblox.thumbnails.AvatarThumbnailType.headshot, size="420x420")
        if thumbnails[0].image_url:
            container.add_item(ui.Section(info, accessory=discord.ui.Thumbnail(thumbnails[0].image_url)))
        else:
            container.add_item(ui.TextDisplay(info))


        await interaction.followup.send(view=ui.LayoutView().add_item(container))


    @roblox.error
    @discord.error
    async def on_whois_error(self, interaction: Interaction, error: app_commands.AppCommandError):
        if isinstance(error, checks.GuildNotAllowed):
            await checks.guild_error_message(interaction)

        if isinstance(error, app_commands.CommandOnCooldown):
            await interaction.response.send_message(f"This command is on cooldown. Retry <t:{int(datetime.datetime.now().timestamp()) + int(error.retry_after)}:R>.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(WhoisCog(bot))