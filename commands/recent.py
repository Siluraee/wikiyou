import discord
from wiki_services import changes_in_server,list_response
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="recent",description="View recent edits across the encyclopedia")
    async def recent(interaction: discord.Interaction):
        rows=changes_in_server(interaction.guild_id)[:100]
        lines=[f"**{safe(a.name)}** · #{number} · {safe(r['section'])}\n"
               f"-# {safe(r.get('editor_name','Unknown'))} · <t:{r['timestamp']}:R>" for a,number,r in rows]
        await list_response(interaction,"Recent edits",lines)
