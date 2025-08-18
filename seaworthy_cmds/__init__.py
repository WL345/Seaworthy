import os

async def setup(bot):
    for fn in os.listdir("./seaworthy_cmds"):
        if fn.endswith(".py"):
            if fn.startswith("__"):
                continue
            await bot.load_extension(f"seaworthy_cmds.{fn[:-3]}")