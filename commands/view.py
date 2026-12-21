import discord
from discord import app_commands
from wiki_data import open_article
from wiki_ui import send_article

def register(wiki):
    @wiki.command(name="view",description="View a member's complete wiki article")
    @app_commands.describe(user="Choose a server member")
    async def view(interaction: discord.Interaction,user: discord.Member):
        await send_article(interaction,open_article(user))
