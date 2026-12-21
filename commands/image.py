import discord
from wiki_data import add_image,WikiError
from wiki_services import editable,bounded,image_extension,changed

def register(wiki):
    @wiki.command(name="image",description="Add an image and caption to an article")
    async def image(interaction: discord.Interaction,user: discord.Member,image: discord.Attachment,caption: str=""):
        editable(interaction,user)
        caption=bounded(caption,250,"Caption",allow_empty=True)
        if image.size>2*1024*1024: raise WikiError("Please upload an image smaller than 2 MB.")
        await interaction.response.defer(ephemeral=True)
        data=await image.read()
        if len(data)>2*1024*1024: raise WikiError("Please upload an image smaller than 2 MB.")
        extension=image_extension(data)
        article=add_image(interaction.guild_id,user.id,interaction.user,extension,data,caption)
        page=len(article.sections)+len(article.extras["images"])-1
        await changed(interaction,article,"Image added",page=page)
