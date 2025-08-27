import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self, dsn: str | None = None):
        self.dsn = dsn or os.getenv("DATABASE_URL")
        self._pool: asyncpg.Pool | None = None

    async def init_pool(self):
        if self._pool is None:
            self._pool = await asyncpg.create_pool(self.dsn)
        return self._pool

    async def update_guild_settings(self, guild_id: int, table: str, columns: dict):
        """
        Update a guild's settings in the database.
        """
        pool = await self.init_pool()
        columns_list = list(columns.keys())
        placeholders = ", ".join([f"${i+2}" for i in range(len(columns_list))])
        update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in columns_list])

        sql = f"""
        INSERT INTO {table} (guild_id, {", ".join(columns_list)})
        VALUES ($1, {placeholders})
        ON CONFLICT (guild_id) DO UPDATE SET
        {update_clause};
        """

        values = [guild_id] + list(columns.values())

        async with pool.acquire() as con:
            await con.execute(sql, *values)

    async def remove_guild_settings(self, guild_id: int, table: str):
        """
        Remove a guild from the database.
        """
        pool = await self.init_pool()
        async with pool.acquire() as con:
            await con.execute(f"DELETE FROM {table} WHERE guild_id = $1", guild_id)

    async def get_guild_settings(self, guild_id: int, table: str) -> dict | None:
        """
        Get a given guild's settings from a certain table.
        """
        pool = await self.init_pool()
        async with pool.acquire() as con:
            row = await con.fetchrow(f"SELECT * FROM {table} WHERE guild_id = $1", guild_id)
            return dict(row) if row else None