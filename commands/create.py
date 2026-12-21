import discord
from discord import app_commands
from wiki_data import create_article,get_article,check_edit,WikiError
from wiki_services import WikiModal,modal_input,changed
from wiki_ui import send_article

class CreateArticle(WikiModal):
    def __init__(self,member):
        super().__init__(title="Create a WikiYou article")
        self.member=member
        self.occupation=modal_input(self,"Occupation or title",limit=80,required=False,placeholder="Occupation")
        self.introduction=modal_input(self,"Introduction",long=True,placeholder="Introduce this member")
    async def on_submit(self,interaction):
        article,created=create_article(self.member,interaction.user,self.occupation.value or "",self.introduction.value)
        if created:
            await changed(interaction,article,"Article created",private=False)
        else:
            await send_article(interaction,article,ephemeral=True)

def register(wiki):
    @wiki.command(name="create",description="Create an article for a member")
    @app_commands.describe(user="Who should the article be about?")
    async def create(interaction: discord.Interaction,user: discord.Member):
        existing=get_article(interaction.guild_id,user.id,deleted=True)
        if existing:
            if existing.deleted: raise WikiError("A WikiYou moderator must restore this deleted article.")
            return await send_article(interaction,existing,ephemeral=True)
        check_edit(interaction.guild_id,interaction.user.id,user.id)
        await interaction.response.send_modal(CreateArticle(user))
