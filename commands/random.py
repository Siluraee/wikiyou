import random
import discord
from wiki_data import server_articles,open_by_id,WikiError
from wiki_ui import send_article

def register(wiki):
    @wiki.command(name="random",description="Open a random article")
    async def random_article(interaction: discord.Interaction):
        articles=server_articles(interaction.guild_id)
        if not articles: raise WikiError("There are no wiki articles yet.")
        article=random.choice(articles)
        await send_article(interaction,open_by_id(article.guild_id,article.user_id))
