import discord
from wiki_services import moderate

def register(wiki):
    @wiki.command(name="protect",description="Prevent public editing of an article")
    async def protect(interaction: discord.Interaction,user: discord.Member):
        await moderate(interaction,user,"Article protected",lambda a:setattr(a,"protected",True))
