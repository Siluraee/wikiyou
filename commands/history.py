import discord
from wiki_data import require_article
from wiki_ui import history_view

def register(wiki):
    @wiki.command(name="history",description="View the complete revision history")
    async def history(interaction: discord.Interaction,user: discord.Member):
        article=require_article(interaction.guild_id,user.id)
        await interaction.response.send_message(view=history_view(article))
