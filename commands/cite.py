import discord
from wiki_data import WikiError
from wiki_services import editable,bounded,valid_url,modify

def register(wiki):
    @wiki.command(name="cite",description="Add a Discord message or URL as a reference")
    async def cite(interaction: discord.Interaction,user: discord.Member,url: str,label: str=""):
        editable(interaction,user)
        url=valid_url(url)
        label=bounded(label,80,"Reference label",allow_empty=True)
        def transform(a):
            refs=a.extras.setdefault("references",[])
            if len(refs)>=100: raise WikiError("An article can contain up to 100 references.")
            if any(ref["url"]==url for ref in refs): raise WikiError("That reference already exists.")
            refs.append({"url":url,"label":label})
        await modify(interaction,user,"Reference added",transform)
