import json
import aiosqlite
import config

async def setup_db():
    """
    Used to setup the DB, unlikely to be used past the bots creation but saving just in case.
    
    If your using VSCode (you should be), I reccommend installing the extension SQLite3 Editor by yy0931
    """
    async with aiosqlite.connect(config.DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS general_settings (
            guild_id INTEGER PRIMARY KEY)
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS erlc_settings (
            guild_id INTEGER PRIMARY KEY,
            api_key TEXT,
            staff_role INTEGER,
            admin_role INTEGER,
            co_role INTEGER)
                         """)
        await db.commit()


def load_guilds():
    """
    Get all guild IDs from servers.json
    
    :return `list`: A list of all guild IDs
    """
    with open(config.GUILDS_PATH, "r") as f:
        data = json.load(f)
    return data.get("guilds", [])
def save_guilds(guild_list):
    """
    Updates the servers.json file with a new list of guilds
    - Mostly used with add_guild and remove_guild
    
    :param `list` guild_list: A list of the new guild IDs
    """
    with open(config.GUILDS_PATH, "w") as f:
        json.dump({"guilds": guild_list}, f, indent=2)
def add_guild(guild_id):
    """
    Add a new guild to the list of guild IDs in servers.json
    
    :param `int` guild_id: The guild ID to add
    
    :return `True`: Always returns True unless something goes horribly wrong and the function can't complete
    """
    guilds = load_guilds()
    if guild_id not in guilds:
        guilds.append(guild_id)
        save_guilds(guilds)
    return True
def remove_guild(guild_id):
    """
    Remove a guild ID from servers.json
    
    :param `int` guild_id: The guild ID to remove
    
    :return `True`: Always returns True unless something goes horribly wrong and the function can't complete
    """
    guilds = load_guilds()
    if guild_id in guilds:
        guilds.remove(guild_id)
        save_guilds(guilds)
    return True

async def update_guild_DB(guild_id: int, table: str, columns: dict):
    """
    Update a guilds settings in the database
    
    :param `int` guild_id: The guild ID to update
    :param `str` table: Which table to update (erlc_settings, general_settings, etc)
    :param `dict` columns: The columns to update with the value as the new value (`{"column": "new value"}`)
    """    

    # No clue what really happens here I made AI do it
    columns_list = list(columns.keys())
    placeholders = ", ".join(["?"] * len(columns_list))
    update_clause = ", ".join([f"{col}=excluded.{col}" for col in columns_list])

    sql = f"""
    INSERT INTO {table} (guild_id, {", ".join(columns_list)})
    VALUES (?, {placeholders})
    ON CONFLICT(guild_id) DO UPDATE SET
    {update_clause};
    """

    values = [guild_id] + list(columns.values())

    async with aiosqlite.connect(config.DB_PATH) as db:
        await db.execute(sql, values)
        await db.commit()
async def remove_guild_DB(guild_id: int, table: str):
    """
    Remove a guild from the database
    
    :param `int` guild_id: The guild ID to remove
    :param `str` table: Which table to remove the guild from
    """
    async with aiosqlite.connect(config.DB_PATH) as db:
        await db.execute(f"DELETE FROM {table} WHERE guild_id = ?", (guild_id,))
        await db.commit()
async def get_info_DB(guild_id: int, table: str):
    """
    Get a given guild's settings from a certain table
    
    :param `int` guild_id: The guild ID to fetch settings for
    :param `str` table: Which table to get the settings from
    
    :return `dict`: A dictionary of all columns and their values (`{"column": "value"}`)
    :return `None`: If no settings are found for the guild & table, return None
    """
    async with aiosqlite.connect(config.DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(f"SELECT * FROM {table} WHERE guild_id = ?", (guild_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None