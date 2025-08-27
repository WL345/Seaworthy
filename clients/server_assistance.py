import config
import json

class Servers:
    def load(self):
        """
        Get all guild IDs from servers.json
        
        :return `list`: A list of all guild IDs
        """
        with open(config.GUILDS_PATH, "r") as f:
            data = json.load(f)
        return data.get("guilds", [])

    def save(self, guild_list):
        """
        Updates the servers.json file with a new list of guilds
        
        *Mostly used with add_guild and remove_guild*
        
        :param `list` guild_list: A list of the new guild IDs
        """
        with open(config.GUILDS_PATH, "w") as f:
            json.dump({"guilds": guild_list}, f, indent=2)

    def add(self, guild_id):
        """
        Add a new guild to the list of guild IDs in servers.json
        
        :param `int` guild_id: The guild ID to add
        
        :return `True`: Always returns True unless something goes horribly wrong and the function can't complete
        """
        guilds = self.load()
        if guild_id not in guilds:
            guilds.append(guild_id)
            self.save(guilds)
        return True

    def remove(self, guild_id):
        """
        Remove a guild ID from servers.json
        
        :param `int` guild_id: The guild ID to remove
        
        :return `True`: Always returns True unless something goes horribly wrong and the function can't complete
        """
        guilds = self.load()
        if guild_id in guilds:
            guilds.remove(guild_id)
            self.save(guilds)
        return True
