import json
import discord
from discord import app_commands
from wiki_data import server_articles
from wiki_ui import ArticleDirectory
from wiki_services import bounded

def register(wiki):
    @wiki.command(name="search",description="Search articles by keywords")
    @app_commands.describe(query="Search biographies, sections, categories and other information")
    async def search(interaction: discord.Interaction,query: str):
        query=bounded(query,100,"Search query")
        words=query.casefold().split()
        articles=[a for a in server_articles(interaction.guild_id) if
                  all(word in (a.name+" "+json.dumps(a.snapshot(),ensure_ascii=False)).casefold() for word in words)]
        articles.sort(key=lambda a:a.name.casefold())
        await interaction.response.send_message(view=ArticleDirectory("Search results",articles))
