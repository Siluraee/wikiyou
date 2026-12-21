import discord
from wiki_data import require_article,historical_article
from wiki_ui import send_article

def register(wiki):
    @wiki.command(name="revision",description="Read a previous version of the article")
    async def revision(interaction: discord.Interaction,user: discord.Member,number: int):
        article=historical_article(require_article(interaction.guild_id,user.id),number)
        await send_article(interaction,article,historical=True)
