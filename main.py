import logging
import os
import discord
from discord import app_commands
from dotenv import load_dotenv

# Load hosting secrets before the database module reads WIKI_DATABASE_PATH.
load_dotenv()

from commands import register_commands
from wiki_data import WikiError,DATABASE

class WikiYou(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default(),allowed_mentions=discord.AllowedMentions.none())
        self.tree=app_commands.CommandTree(self)
        self.tree.error(self.command_error)
        self.cleaned=False
        self.ready_to_clean=False

    async def setup_hook(self):
        wiki=register_commands(self.tree)
        commands=list(wiki.walk_commands())
        leaves=[c for c in commands if isinstance(c,app_commands.Command)]
        if len(leaves)!=39:
            raise RuntimeError(f"Expected 39 WikiYou commands, found {len(leaves)}")
        await self.tree.sync()
        for command in leaves:
            logging.info("Registered /%s",command.qualified_name)
        logging.info("Registered %s WikiYou commands. Database: %s",len(leaves),DATABASE)
        self.ready_to_clean=True

    async def on_ready(self):
        logging.info("WikiYou online as %s in %s servers.",self.user,len(self.guilds))
        if self.cleaned or not self.ready_to_clean:
            return
        self.cleaned=True
        # Remove only old guild-local copies of the WikiYou prototype.
        for guild in self.guilds:
            try:
                for command in await self.tree.fetch_commands(guild=guild):
                    if command.name=="wiki" and command.type==discord.AppCommandType.chat_input:
                        option_names={o.name for o in command.options}
                        if option_names and option_names.issubset({"view","help","create","home","edit","color"}):
                            await command.delete()
                            logging.info("Removed old WikiYou registration from %s",guild.name)
            except discord.HTTPException:
                logging.warning("Could not inspect old commands in %s",guild.name)

    async def command_error(self,interaction,error):
        cause=getattr(error,"original",error)
        if isinstance(cause,WikiError):
            message=str(cause)
        elif isinstance(cause,discord.Forbidden):
            message="WikiYou does not have permission to complete this action."
        else:
            logging.error("Command failed: %s",cause,exc_info=cause)
            message="WikiYou could not complete this command. Check the bot console."
        if interaction.response.is_done():
            await interaction.followup.send(message,ephemeral=True)
        else:
            await interaction.response.send_message(message,ephemeral=True)

if __name__=="__main__":
    logging.basicConfig(level=logging.INFO)
    token=os.getenv("DISCORD_TOKEN") or os.getenv("TOKEN")
    if not token: raise RuntimeError("Missing Discord bot token.")
    WikiYou().run(token)
