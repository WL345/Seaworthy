import aiohttp
import time
import config
import aiosqlite
from cachetools import TTLCache

api_cache = TTLCache(maxsize=500, ttl=10) # 500 items & expires after 5s


async def get_data(endpoint: str, api_key: str):
    """Get API data, either from cache or directly from the PRC API.

    :param `str` endpoint: The API endpoint to access
    :param `str` api_key: The API key to use
    
    :return `str`: Returned if an error occurs (#1)
    :return `discord.Embed`: Returned if an error occurs (#2)
    :return `list`: Default API return
    :return `dict`: Default API return
    """


    cache_key = (api_key, endpoint)
    if cache_key in api_cache:
        return api_cache[cache_key]

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{config.PRC_API_LINK}/{endpoint}", 
            headers={"server-key": api_key}
        ) as resp:
            data = await resp.json()
            
            if resp.status == 200:
                api_cache[cache_key] = data
                return data
            
            elif resp.status in (403, 429):
                code = data.get("code")
                if code == 0:
                    return config.unknown_error_message("Unknown Error with PRC API (0)")
                elif code in (2001, 2002, 2004):
                    return "Invalid API Key...?"
                elif code == 4001:
                    return f"We're being ratelimited. Retry <t:{int(time.time()) + int(data['retry_after'])}:R>"
            
            else:
                return config.unknown_error_message(
                    f"Internal error getting API data\nStatus {resp.status} - {resp.reason}"
                )

    return config.unknown_error_message("Status not found (get_data)")

async def get_api_key(guild_id: int) -> str:
    """
    Get the API key for a given guild
    
    :param `int` guild_id: The guild ID
    
    :return `str`: Either the API key or an error (starting with "error - ")
    """

    async with aiosqlite.connect(config.DB_PATH) as db:
            async with db.execute("SELECT api_key FROM erlc_settings WHERE guild_id = ?", (guild_id,)) as cursor:
                row = await cursor.fetchone()

                if not row:
                    return "error - No guild found - get_api_key"
                if not row[0]:
                    return "error - No API Key found - get_api_key"

                return row[0]
