import discord
from wiki_services import moderate

def register(wiki):
    @wiki.command(name="unprotect",description="Restore public editing")
    async def unprotect(interaction: discord.Interaction,user: discord.Member):
        await moderate(interaction,user,"Article protection removed",lambda a:setattr(a,"protected",False))
