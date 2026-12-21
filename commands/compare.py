import discord
from wiki_data import require_article,get_snapshot
from wiki_services import diff_pages
from wiki_ui import PagedText,safe

def register(wiki):
    @wiki.command(name="compare",description="Compare two revisions and highlight changes")
    async def compare(interaction: discord.Interaction,user: discord.Member,before: int,after: int):
        a=require_article(interaction.guild_id,user.id)
        pages=diff_pages(get_snapshot(a,before),get_snapshot(a,after))
        await interaction.response.send_message(view=PagedText("Compare revisions",pages,
            color=a.color,subtitle=f"{safe(a.name)} · #{before} → #{after}"))
