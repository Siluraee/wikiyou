import discord
from wiki_data import require_article,set_watch
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="watch",description="Receive notifications when an article is edited")
    async def watch(interaction: discord.Interaction,user: discord.Member):
        a=require_article(interaction.guild_id,user.id)
        set_watch(interaction.guild_id,user.id,interaction.user.id,True)
        await interaction.response.send_message(f"You are watching **{safe(a.name)}**. "
            "WikiYou will try to DM you when someone else edits this article.",ephemeral=True)
