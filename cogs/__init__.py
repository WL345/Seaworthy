import os

async def setup(bot):
    for fn in os.listdir("./cogs"):
        if fn.endswith(".py"):
            if fn.startswith("__"):
                continue
            await bot.load_extension(f"cogs.{fn[:-3]}")