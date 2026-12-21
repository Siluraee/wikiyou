import discord
from wiki_data import server_articles
from wiki_ui import ArticleDirectory

def register(wiki):
    @wiki.command(name="trending",description="View the most frequently visited articles")
    async def trending(interaction: discord.Interaction):
        articles=sorted(server_articles(interaction.guild_id),key=lambda a:(-a.views,a.name.casefold()))
        await interaction.response.send_message(view=ArticleDirectory("Trending articles",articles,
            details=lambda a:f"{a.views} views"))
