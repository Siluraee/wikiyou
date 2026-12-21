import discord
from wiki_services import contributors,list_response
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="achievements",description="View a member's contributor achievements")
    async def achievements(interaction: discord.Interaction,user: discord.Member):
        stats=contributors(interaction.guild_id).get(user.id,{"edits":0,"articles":set()})
        edits=stats["edits"]
        count=len(stats["articles"])
        badges=[("First contribution",edits>=1),("Regular editor",edits>=10),
                ("Archivist",edits>=50),("Century club",edits>=100),
                ("Wiki explorer",count>=5),("Server historian",count>=20)]
        lines=[f"**{'🏆' if earned else '🔒'} {name}**" for name,earned in badges]
        await list_response(interaction,"Contributor achievements",lines,
                            f"{safe(user.display_name)} · {edits} contributions · {count} articles")
