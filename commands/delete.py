import discord
from wiki_data import require_mod,require_article,change,audit,WikiError
from wiki_services import WikiModal,modal_input,background,log_event
from wiki_ui import safe

class DeleteArticle(WikiModal):
    def __init__(self,article):
        super().__init__(title="Delete wiki article")
        self.article=article
        self.confirm=modal_input(self,"Type DELETE to confirm",limit=6)
    async def on_submit(self,interaction):
        require_mod(interaction.user.id)
        if self.confirm.value.strip()!="DELETE": raise WikiError("Deletion cancelled.")
        a=change(self.article.guild_id,self.article.user_id,interaction.user,"Article deleted",
                 lambda article:setattr(article,"deleted",True),expected=self.article.revision,moderation=True)
        audit(a.guild_id,interaction.user.id,"Article deleted",a.user_id)
        background(log_event(interaction.client,a.guild_id,f"WikiYou article {a.user_id} deleted by {interaction.user.id}."))
        await interaction.response.send_message(f"Deleted **{safe(a.name)}**. It can be restored by a WikiYou moderator.",ephemeral=True)

def register(wiki):
    @wiki.command(name="delete",description="Delete an article")
    async def delete(interaction: discord.Interaction,user: discord.Member):
        require_mod(interaction.user.id)
        article=require_article(interaction.guild_id,user.id)
        await interaction.response.send_modal(DeleteArticle(article))
