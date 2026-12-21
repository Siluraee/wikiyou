import discord
from wiki_data import open_by_id,WikiError
from wiki_services import featured_article
from wiki_ui import send_article

def register(wiki):
    @wiki.command(name="featured",description="View the featured article of the day")
    async def featured(interaction: discord.Interaction):
        a=featured_article(interaction.guild_id)
        if a is None: raise WikiError("There are no wiki articles yet.")
        await send_article(interaction,open_by_id(a.guild_id,a.user_id))
