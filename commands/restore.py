import discord
from wiki_data import require_mod,require_article,WikiError
from wiki_services import moderate

def register(wiki):
    @wiki.command(name="restore",description="Recover a deleted article")
    async def restore(interaction: discord.Interaction,user: discord.Member):
        require_mod(interaction.user.id)
        article=require_article(interaction.guild_id,user.id,deleted=True)
        if not article.deleted: raise WikiError("This article is already active.")
        await moderate(interaction,user,"Article restored",lambda a:setattr(a,"deleted",False))
