import discord
from wiki_data import get_snapshot,change,WikiError
from wiki_services import editable,changed,WikiModal,modal_input

class RevertModal(WikiModal):
    def __init__(self,article,number):
        super().__init__(title="Restore a revision")
        self.article,self.number=article,number
        self.confirm=modal_input(self,"Type REVERT to confirm",limit=6)
    async def on_submit(self,interaction):
        if self.confirm.value.strip()!="REVERT": raise WikiError("Reversion cancelled.")
        def transform(a):
            current_color=a.color
            a.apply(get_snapshot(a,self.number))
            # The article owner controls its accent; a public revert cannot change it.
            if interaction.user.id!=a.user_id:
                a.color=current_color
            a.reverts+=1
        article=change(self.article.guild_id,self.article.user_id,interaction.user,
                       f"Reverted to revision #{self.number}",transform,expected=self.article.revision)
        await changed(interaction,article,f"Restored revision #{self.number}")

def register(wiki):
    @wiki.command(name="revert",description="Restore a previous revision")
    async def revert(interaction: discord.Interaction,user: discord.Member,number: int):
        a=editable(interaction,user)
        get_snapshot(a,number)
        await interaction.response.send_modal(RevertModal(a,number))
