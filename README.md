# Seaworthy

A Discord bot for communities that run a private server in Emergency Response: Liberty County (ER:LC) on Roblox. It brings in-game information into Discord and adds some server tools. It's written in Python with discord.py and is still in development.

## Features

- `/setup`: paged setup menu to register a Discord server, link an ER:LC server by API key and choose staff roles
- `/erlc info`, `/erlc players`, `/erlc cmdlogs`: server details, who is in game and recent in-game commands
- `/whois discord` and `/whois roblox`: profile lookups for either platform
- Support and bug report tickets, with claiming, closing and saved transcripts
- A to-do board for the developers, built on a forum channel
- `/load`, `/unload` and `/reload` to update parts of the bot while it runs

Tickets and the to-do board are for Seaworthy's own support server.

## How it works

- Commands are grouped into cogs, in `cogs/` and `seaworthy_cmds/`
- `clients/prc_api.py` calls the PRC API (the official ER:LC API). It caches responses for 10 to 30 seconds and reports rate limits to the user
- Server settings are stored in PostgreSQL through `asyncpg`
- `utils/checks.py` limits `/erlc` commands to registered servers and staff roles

## Running it

You'll need Python 3.12 or newer, a PostgreSQL database and a Discord bot token with the server members and presence intents turned on.

1. Run `pip install -r requirements.txt`.
2. Create a `.env` file with `DEV_TOKEN` and `DATABASE_URL`.
3. Create `storage/servers.json` containing `{"guilds": []}`.
4. Create the tables:

```sql
CREATE TABLE api_keys (guild_id BIGINT PRIMARY KEY, erlc_api TEXT);
CREATE TABLE erlc_settings (guild_id BIGINT PRIMARY KEY, staff_role BIGINT,
    admin_role BIGINT, co_role BIGINT, server_name TEXT);
```

5. Run `python main.py`.

Server, channel, role and emoji IDs are specific to Seaworthy's own Discord, so replace them to run your own copy.

## Limitations

- `/erlc vehicles` is unfinished
- `main.py` currently loads only the management, events and ER:LC modules
