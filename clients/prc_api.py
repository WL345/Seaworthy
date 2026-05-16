import time
import typing
from dataclasses import dataclass

import aiohttp
from cachetools import TTLCache
from discord import Embed

import config


@dataclass
class RequestError:
    status: int
    message: str
    details: typing.Optional[str] = None
    
    def known_error(self) -> Embed:
        msg = f"[{self.status}] {self.message}"
        msg += f"\n-# {self.details}" if self.details else ""
        return config.known_error_message(msg)
    def unknown_error(self) -> Embed:
        msg = f"[{self.status}] {self.message}"
        msg += f"\n-# {self.details}" if self.details else ""
        return config.unknown_error_message(msg)

@dataclass
class ServerInfo:
    server_name: str
    owner_id: int
    co_owner_ids: list[int]
    active_players: int
    max_players: int
    join_key: str
    account_verification_enabled: str
    team_balance_enabled: bool

@dataclass
class Player:    
    username: str
    user_id: int
    team: typing.Optional[str] = None
    permissions: typing.Optional[
        typing.Literal[
            "Server Owner",
            "Server Co-Owner",
            "Server Administrator",
            "Server Moderator",
            "Normal"
        ]
    ] = None
    callsign: typing.Optional[str] = None

@dataclass
class Vehicle:
    owner_name: str
    vehicle_name: str
    texture: str

@dataclass
class ConnectionRecord:
    username: str
    user_id: int
    timestamp: int
    action: typing.Literal["join", "leave"]

@dataclass
class Ban:
    username: str
    user_id: int

@dataclass
class KillRecord:
    killer_name: str
    killer_id: int
    victim_name: str
    victim_id: int
    timestamp: int

@dataclass
class CommandRecord:
    username: str
    user_id: int
    timestamp: int
    command: str

@dataclass
class ModCall:
    caller_name: str
    caller_id: int
    timestamp: int
    mod_name: typing.Optional[str]
    mod_id: typing.Optional[str]


class PRCCache:
    def __init__(self): 
        self.players_cache = TTLCache(maxsize=100, ttl=15)
        self.vehicles_cache = TTLCache(maxsize=100, ttl=15)
        self.joinlogs_cache = TTLCache(maxsize=100, ttl=15)
        self.queue_cache = TTLCache(maxsize=100, ttl=15)
        self.commandlogs_cache = TTLCache(maxsize=100, ttl=15)
        self.killlogs_cache = TTLCache(maxsize=100, ttl=15)

        self.staff_cache = TTLCache(maxsize=100, ttl=30)
        self.bans_cache = TTLCache(maxsize=100, ttl=30)

        self.modcalls_cache = TTLCache(maxsize=100, ttl=10)
        self.server_cache = TTLCache(maxsize=100, ttl=20)


    def get_cache(self, cache) -> TTLCache:
        cache = getattr(self, f"{cache}_cache", None)
        if cache is None:
            raise ValueError("Cache not found")
        return cache

    def clear_cache(self, cache) -> None:
        cache = getattr(self, f"{cache}_cache", None)
        if not cache:
            return
        
        cache.clear()

    def clear_all_cache(self) -> None:
        for item in dir(self):
            if item.endswith("cache"):
                cache: TTLCache = getattr(self, f"{item}_cache")
                cache.clear()

class PRCClient:
    def __init__(self, bot, base_url):
        self.bot = bot
        self.base_url = base_url
        self.session = aiohttp.ClientSession()
    
    async def get_api_key(self, guild_id: int) -> str | None:  
        """ Return a server's ER:LC API key, from guild ID"""
        row = await self.bot.db.get_guild_settings(guild_id, "api_keys")
        return row["erlc_api"] if row else None

    async def api_reqeust(
        self, 
        endpoint: str, 
        api_key: str
        ) -> tuple[int, typing.Any]:
        """
        Complete a request to the PRC API (or get info from the cache).
        
        *Generic function, meant for use within other methods*
        
        :param `str` endpoint: The API endpoint to access
        :param `str` api_key: The API key to use
        
        :return `tuple[int, Any]`: The status code (int) alongside a `dict` of the erorr message (if status != 200),
        or the API response. Check [here](https://apidocs.policeroleplay.community/for-developers/api-reference) for each response type.
        """

        cache = self.bot.prc_cache.get_cache(endpoint if endpoint else "server")
        if api_key in cache:
            return 200, cache[api_key]

        async with self.session.request(
            "GET",
            f"{config.PRC_API_LINK}/{endpoint}",
            headers={"server-key": api_key}
        ) as resp:
            try:
                resp_data = await resp.json()
            except Exception:
                resp_data = {}

            if resp.status == 200:
                cache[api_key] = resp_data
                return 200, resp_data

            elif resp.status == 403:
                code = resp_data.get("code")
                if code in (2001, 2002, 2004):
                    return 403, {"error": "Invalid API Key"}
                elif code == 0:
                    return 403, {"error": "Unknown error with PRC API (0)"}

            elif resp.status == 429:
                retry_after = int(resp_data.get("retry_after", 5))
                return 429, {"error": f"Rate limited. Retry <t:{int(time.time()) + retry_after}:R>"}

            else:
                return resp.status, {"error": f"Internal error getting API data - {resp.reason}"}

        return 500, {"error": "Unknown status in API request"}

    async def get_server_status(self, api_key: str) -> ServerInfo | RequestError:
        code, data = await self.api_reqeust("", api_key)
        
        if code != 200:
            return RequestError(code, data["error"])

        return ServerInfo(
            server_name=data["Name"],
            owner_id=data["OwnerId"],
            co_owner_ids=data["CoOwnerIds"],
            active_players=data["CurrentPlayers"],
            max_players=data["MaxPlayers"],
            join_key=data["JoinKey"],
            account_verification_enabled=data["AccVerifiedReq"],
            team_balance_enabled=data["TeamBalance"]
            )
    
    async def get_players(self, api_key: str) -> list[Player] | RequestError:
        code, data = await self.api_reqeust("players", api_key)
        
        if code != 200:
            return RequestError(code, data["error"])
        
        players = []
        for user in data:
            players.append(
                Player(
                    username=user["Player"].split(":")[0],
                    user_id=user["Player"].split(":")[1],
                    permissions=user["Permission"],
                    team=user["Team"],
                    callsign=user.get("Callsign")
                )
            )
        return players
    
    async def get_vehicles(self, api_key: str) -> list[Vehicle] | RequestError:
        code, data = await self.api_reqeust("vehicles", api_key)
        
        if code != 200:
            return RequestError(code, data["error"])

        vehicles = []
        for vehicle in data:
            vehicles.append(
                Vehicle(
                    owner_name=vehicle["Owner"],
                    vehicle_name=vehicle["Name"],
                    texture=vehicle["Texture"]
                )
            )
        return vehicles
    
    async def get_connection_logs(self, api_key: str) -> list[ConnectionRecord] | RequestError:
        code, data = await self.api_reqeust("joinlogs", api_key)
        
        if code != 200:
            return RequestError(code, data)

        connections = []
        for log in data:
            connections.append(
                ConnectionRecord(
                    username=log["Player"].split(":")[0],
                    user_id=log["Player"].split(":")[1],
                    timestamp=log["Timestamp"],
                    action="join" if log["Join"] else "leave"
                )
            )
        return connections
    
    async def get_bans(self, api_key: str) -> list[Ban] | RequestError:
        code, data = await self.api_reqeust("bans", api_key)
    
        if code != 200:
            return RequestError(code, data)

        bans = []
        for id, name in data.items():
            bans.append(
                Ban(
                    username=name,
                    user_id=id
                )
            )
        return bans
        
    async def get_kill_logs(self, api_key: str) -> list[KillRecord] | RequestError:
        code, data = await self.api_reqeust("killlogs", api_key)
        
        if code != 200:
            return RequestError(code, data)
        
        kills = []
        for log in data:
            kills.append(
                KillRecord(
                    killer_name=log["Killer"].split(":")[0],
                    killer_id=log["Killer"].split(":")[1],
                    victim_name=log["Killed"].split(":")[0],
                    victim_id=log["Killed"].split(":")[1],
                    timestamp=log["Timestamp"]
                )
            )
        return kills
    
    async def get_command_logs(self, api_key: str) -> list[CommandRecord] | RequestError:
        code, data = await self.api_reqeust("commandlogs", api_key)
        
        if code != 200:
            return RequestError(code, data)
        
        commands = []
        for cmd in data:
            commands.append(
                CommandRecord(
                    username=cmd["Player"].split(":")[0],
                    user_id=cmd["Player"].split(":")[1],
                    timestamp=cmd["Timestamp"],
                    command=cmd["Command"]
                )
            )
        return commands

    async def get_modcall_logs(self, api_key: str) -> list[ModCall] | RequestError:
        code, data = await self.api_reqeust("modcalls", api_key)
        
        if code != 200:
            return RequestError(code, data)
        
        modcalls = []
        for call in data:
            modcalls.append(
                ModCall(
                    caller_name=call["Caller"].split(":")[0],
                    caller_id=call["Caller"].split(":")[1],
                    timestamp=call["Timestamp"],
                    mod_name=call.get["Moderator"].split(":")[0],
                    mod_id=call.get["Moderator"].split(":")[1]
                )
            )
        return modcalls

    async def get_server_staff(self, api_key: str) -> dict[str, list[Player]] | RequestError:
        """ Returns a similar format to the API, except with a `Player` obj instead of IDs or usernames """
        code, data = await self.api_reqeust("staff", api_key)

        if code != 200:
            return RequestError(code, data)
        
        staff = {}
        co_owner_users = await self.bot.roblox.get_users(data["CoOwners"])
        staff["Co_Owners"] = [Player(user.name, user.id, permissions="Server Co-Owner") for user in co_owner_users]
        staff["Admins"] = [Player(name, id, permissions="Server Administrator") for id, name in data["Admins"].items()]
        staff["Mods"] = [Player(name, id, permissions="Server Moderator") for id, name in data["Mods"].items()]
        
        return staff
    
    async def get_queue(self, api_key: str) -> list[Player] | RequestError:
        code, data = await self.api_reqeust("queue", api_key)
    
        if code != 200:
            return RequestError(code, data)
        
        users = await self.bot.roblox.get_users(data)
        return [Player(user.name, user.id) for user in users]