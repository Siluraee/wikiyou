import logging
import os

import discord
from discord import app_commands
from dotenv import load_dotenv

from commands import register_commands

load_dotenv()


class WikiYou(discord.Client):

    def __init__(self):
        super().__init__(
            intents=discord.Intents.default(),
            allowed_mentions=discord.AllowedMentions.none(),
        )

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        register_commands(self.tree)
        synced = await self.tree.sync()

        logging.info(
            "Synced %s global command groups.",
            len(synced)
        )

    async def on_ready(self):
        logging.info(
            "WikiYou online as %s in %s servers.",
            self.user,
            len(self.guilds)
        )


if __name__ == "__main__":

    token = os.getenv("DISCORD_TOKEN") or os.getenv("TOKEN")

    if not token:
        raise RuntimeError("Missing Discord bot token.")

    logging.basicConfig(level=logging.INFO)
    WikiYou().run(token)
