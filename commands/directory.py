import discord
from wiki_data import server_articles
from wiki_ui import ArticleDirectory

def register(wiki):
    @wiki.command(name="directory",description="Browse all existing articles alphabetically")
    async def directory(interaction: discord.Interaction):
        articles=sorted(server_articles(interaction.guild_id),key=lambda a:a.name.casefold())
        await interaction.response.send_message(view=ArticleDirectory("Article directory",articles))
