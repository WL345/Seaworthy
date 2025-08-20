import discord
from discord import ui
from discord.ext import commands # TODO: format imports after completion
import config


type_to_tag = {
    "todo": 1404930073735467089,
    "doing": 1404930005095420015,
    "done": 1404930011747717223,
    "1": 1405746942230794351,
    "2": 1405747001194184908,
    "3": 1405747055762210837,
    "4": 1405747297890865234, 
    "bug": 1406475788806520924,
    "feature": 1406475908407234762,
    "existing": 1406475967383343134
}

async def create_button_callback(interaction1: discord.Interaction):
    # interaction1 = interaction
    assert interaction1.guild
    dev = interaction1.guild.get_role(1400876381562474546)
    member = interaction1.guild.get_member(interaction1.user.id)
    assert member
    if dev not in member.roles:
        return await interaction1.response.send_message("Now how did you get access to this channel? You aren't a dev", ephemeral=True)
    
    class SelectView(ui.LayoutView):
        def __init__(self):
            super().__init__()
            self.name = None
            self.desc = None
            self.type = None
            self.prio = None

            select_type_row = ui.ActionRow()
            select_prio_row = ui.ActionRow()
            button_finish_row = ui.ActionRow()

            async def task_name_callback(interaction: discord.Interaction): 
                task_modal = ui.Modal(title="Task Creation")
                task_name = discord.ui.TextInput(label="Task", default=self.name if self.name else None)
                task_desc = discord.ui.TextInput(label="Description/Reasoning", style=discord.TextStyle.paragraph, required=False, default=self.desc if self.desc else None)
                task_modal.add_item(task_name)
                task_modal.add_item(task_desc)
                
                await interaction.response.send_modal(task_modal)
                
                async def on_submit(interaction: discord.Interaction):
                    self.name = task_name.value
                    self.desc = task_desc.value
                    await interaction.response.send_message("✅", ephemeral=True)
                task_modal.on_submit = on_submit

            name_button = ui.Button(label="Name Task")
            name_button.callback = task_name_callback
            
            select_type = ui.Select(
                placeholder="Select Task Type",
                options=[
                    discord.SelectOption(label="Bug Fix", emoji="🪲", value="bug"),
                    discord.SelectOption(label="New Feature", emoji="🤩", value="feature"),
                    discord.SelectOption(label="Edit Existing Feature", emoji="➕", value="existing")
                ]
            )
            async def select_type_callback(interaction: discord.Interaction):
                self.type = select_type.values[0]
                await interaction.response.send_message("✅", ephemeral=True)
        
            select_prio = ui.Select(
                placeholder="Select Priority",
                options=[
                    discord.SelectOption(label="Top Priority", description="Needs to be done ASAP", value="1"),
                    discord.SelectOption(label="Medium Priority", description="Needs to be done soon, but not the most important", value="2"),
                    discord.SelectOption(label="Low Priority", description="Sooner rather than later", value="3"),
                    discord.SelectOption(label="Lowest Priority", description="It'll happen when it happens", value="4"),

                ]
            )
            async def select_prio_callback(interaction: discord.Interaction):
                self.prio = select_prio.values[0]
                await interaction.response.send_message("✅", ephemeral=True)

            finish_button = ui.Button(label="Finish", style=discord.ButtonStyle.green)
            async def finish_button_callback(interaction: discord.Interaction):
                if not self.type or not self.prio or not self.name:
                    return await interaction.response.send_message("Input all required fields before continuing (name, type, priority)", ephemeral=True)

                assert interaction.guild
                forum = interaction.guild.get_channel(1404929940713111582)
                assert isinstance(forum, discord.ForumChannel)

                type_tag = forum.get_tag(type_to_tag[self.type])
                prio_tag = forum.get_tag(type_to_tag[self.prio])
                todo_tag = forum.get_tag(type_to_tag["todo"])
                
                assert type_tag and prio_tag and todo_tag

                view = MarkDoneView(self.desc, interaction.user.mention)
                thread = await forum.create_thread(name=self.name, view=view, applied_tags=[todo_tag, type_tag, prio_tag])
                
                response = await interaction1.original_response()
                await response.edit(view=ui.LayoutView().add_item(ui.TextDisplay(f"Successfully created a task - https://discord.com/channels/{interaction.guild.id}/{thread.thread.id}")))
                
            select_type.callback = select_type_callback
            select_prio.callback = select_prio_callback
            finish_button.callback = finish_button_callback
            select_type_row.add_item(select_type)
            select_prio_row.add_item(select_prio)
            button_finish_row.add_item(finish_button)
                
            container = ui.Container()

            container.add_item(ui.TextDisplay("Select the task type:"))
            container.add_item(select_type_row)
            container.add_item(ui.TextDisplay("Select the task priority:"))
            container.add_item(select_prio_row)
            container.add_item(
                ui.Section(
                    "Lastly, describe what the task is:",
                    accessory=name_button
                )
            )
    
            self.add_item(container)
            self.add_item(button_finish_row)
     
    view = SelectView()
    await interaction1.response.send_message(view=view, ephemeral=True)
            
class MainView(ui.LayoutView): 
    def __init__(self):
        super().__init__(timeout=None)
        
        button = ui.Button(label="Create Task", style=discord.ButtonStyle.green, custom_id="todo:button:create_task")
        button.callback = create_button_callback # type: ignore

        container = ui.Container(accent_color=config.colors.SEAWORTHY_BLUE)

        header = ui.TextDisplay("""
        ## Hello, Seaworthy Devs!
        > This channel is the to-do list for the bot (as per the name...)
        > To create a task/to-do item, either click the button below (prefered) or create a post, but make sure to follow the guidelines.""")
        guidelines = ui.TextDisplay("""
        ### Guidelines
        1. Each post must have one task to complete. It doens't matter how big or small, it must'nt be more than one.
        2. Select the proper tags for each task. There are two different categories - types (bug, new feature, existing feature) & priority level (1-4). Only one tag per category is allowed.""")
        how_to = ui.TextDisplay("""
        ### How To Create a Task
        1. Click "Create Task below"
        2. Enter the task within the modal
        3. Select the type of task
        4. Select the task priority
        Boom! A new post should have just been made. If you're beginning work on the task immediately, change the tags!""")
        button_section = ui.Section("‎", accessory=button)
        media = ui.MediaGallery().add_item(media=config.images.SEAWORTHY_BANNER)

        container.add_item(ui.TextDisplay("# Seaworthy Developer To-Do List"))
        container.add_item(media)
        container.add_item(header)
        container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))
        container.add_item(guidelines)
        container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))
        container.add_item(how_to)
        container.add_item(ui.TextDisplay("-# Make sure to mark the task as \"Done\" when you complete it!"))
        container.add_item(button_section)

        self.add_item(container)
class MarkDoneView(ui.LayoutView):
    def __init__(self, desc: str | None = None, created_by: str = ""):
        super().__init__(timeout=None)

        self.mark_done = ui.Button(label="Mark as Complete", style=discord.ButtonStyle.green, custom_id="todo:button:mark_complete")
        self.mark_done.callback = self.mark_done_callback

        container = ui.Container()
        if desc:
            container.add_item(ui.TextDisplay(f"{desc}"))
            container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.small))
        container.add_item(
            ui.Section(
                f"Created by {created_by}.",
                accessory=self.mark_done,
            )
        )
        self.add_item(container)

    async def mark_done_callback(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        assert interaction.guild and interaction.channel
        thread = interaction.guild.get_thread(interaction.channel.id)
        forum = interaction.guild.get_channel(1404929940713111582)
        assert isinstance(forum, discord.ForumChannel) and isinstance(thread, discord.Thread)

        og_tags = thread.applied_tags

        done_tag = forum.get_tag(type_to_tag["done"])
        assert done_tag
        await thread.add_tags(done_tag)

        for tag in og_tags:
            await thread.remove_tags(tag)
        og_tags = ", ".join([tag.name for tag in og_tags])
        
        done_tag = forum.get_tag(type_to_tag["done"])
        assert done_tag
        await thread.add_tags(done_tag)
        await thread.edit(locked=True)
        await thread.send(f"This task has been marked as **complete** by {interaction.user.mention}. You can always unlock the thread and revert the tags if you feel it needs to be revisited. \
                            \n-# Previously Applied Tags: {og_tags}")
    
@discord.app_commands.guilds(discord.Object(id=config.SEAWORTHY_SERVER))
class ToDoGroup(commands.GroupCog, group_name="todo", group_description="To-Do command group for Seaworthy Devs"):
    @discord.app_commands.command(name="setup")
    async def setup(self, interaction: discord.Interaction):
        assert interaction.guild
        forum = interaction.guild.get_channel(1404929940713111582)
        assert isinstance(forum, discord.ForumChannel)
        done_tag = forum.get_tag(type_to_tag["done"])
        assert done_tag
        view = MainView()
        thread = await forum.create_thread(name="To-Do Information", view=view, applied_tags=[done_tag])
        try:
            await thread.thread.edit(pinned=True)
        except Exception:
            return await interaction.response.send_message(f"Successfully created the to-do information post - https://discord.com/channels/{interaction.guild.id}/{thread.thread.id}! I wasn't able to pin it, due to a post already being pinned.", ephemeral=True)
        await interaction.response.send_message(f"Successfully created the to-do information post - https://discord.com/channels/{interaction.guild.id}/{thread.thread.id}!", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(ToDoGroup())
    
    bot.add_view(MainView())
    bot.add_view(MarkDoneView())
    
    await bot.tree.sync(guild=discord.Object(id=config.SEAWORTHY_SERVER))
    