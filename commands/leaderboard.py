import discord
from wiki_services import contributors,list_response
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="leaderboard",description="Rank the most active contributors")
    async def leaderboard(interaction: discord.Interaction):
        ranks=sorted(contributors(interaction.guild_id).values(),key=lambda r:(-r["edits"],r["name"].casefold()))
        lines=[f"**#{i} — {safe(r['name'])}**\n-# {r['edits']} contributions · {len(r['articles'])} articles"
               for i,r in enumerate(ranks,1)]
        await list_response(interaction,"Contributor leaderboard",lines)
