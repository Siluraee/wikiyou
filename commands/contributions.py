import discord
from wiki_services import changes_in_server,list_response
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="contributions",description="View every contribution made by a member")
    async def contributions(interaction: discord.Interaction,user: discord.Member):
        rows=[(a,n,r) for a,n,r in changes_in_server(interaction.guild_id) if r.get("editor_id")==user.id]
        lines=[f"**{safe(a.name)}** · #{number} · {safe(r['section'])}\n-# <t:{r['timestamp']}:R>"
               for a,number,r in rows]
        await list_response(interaction,"Contributions",lines,f"{safe(user.display_name)} · {len(rows)} entries")
