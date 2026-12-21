import discord
from wiki_data import require_article,WikiError
from wiki_services import editable,modify

def register(wiki):
    @wiki.command(name="link",description="Link another member's article")
    async def link(interaction: discord.Interaction,user: discord.Member,target: discord.Member,remove: bool=False):
        editable(interaction,user)
        if user.id==target.id: raise WikiError("Choose another member.")
        if not remove: require_article(interaction.guild_id,target.id)
        def transform(a):
            links=a.extras.setdefault("links",[])
            if remove:
                if target.id not in links: raise WikiError("That article is not linked.")
                links.remove(target.id)
            else:
                if target.id in links: raise WikiError("That article is already linked.")
                if len(links)>=100: raise WikiError("An article can have up to 100 links.")
                links.append(target.id)
        await modify(interaction,user,"Article link removed" if remove else "Article linked",transform)
