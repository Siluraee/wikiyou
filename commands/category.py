import discord
from wiki_data import WikiError
from wiki_services import editable,bounded,modify

def register(wiki):
    @wiki.command(name="category",description="Assign an article to a category")
    async def category(interaction: discord.Interaction,user: discord.Member,name: str,remove: bool=False):
        editable(interaction,user)
        name=bounded(name,40,"Category")
        def transform(a):
            categories=a.extras.setdefault("categories",[])
            match=next((c for c in categories if c.casefold()==name.casefold()),None)
            if remove:
                if match is None: raise WikiError("That category is not assigned.")
                categories.remove(match)
            else:
                if match is not None: raise WikiError("That category is already assigned.")
                if len(categories)>=15: raise WikiError("An article can have up to 15 categories.")
                categories.append(name)
        await modify(interaction,user,"Category removed" if remove else "Category assigned",transform)
