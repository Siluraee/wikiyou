import discord
from discord import app_commands,ui
from wiki_data import change,WikiError
from wiki_services import editable,section_key,section_autocomplete,changed,WikiModal,modal_input

class RemoveSection(WikiModal):
    def __init__(self,article,section):
        super().__init__(title="Remove section")
        self.article,self.section=article,section
        self.confirm=modal_input(self,"Type REMOVE to confirm",limit=6)
    async def on_submit(self,interaction):
        if self.confirm.value.strip()!="REMOVE": raise WikiError("Removal cancelled.")
        a=change(self.article.guild_id,self.article.user_id,interaction.user,"Removed section: "+self.section,
                 lambda article: article.sections.pop(self.section),expected=self.article.revision)
        await changed(interaction,a,f"Removed {self.section}")

def register(wiki):
    @wiki.command(name="removesection",description="Remove an existing section")
    @app_commands.autocomplete(section=section_autocomplete)
    async def removesection(interaction: discord.Interaction,user: discord.Member,section: str):
        a=editable(interaction,user)
        await interaction.response.send_modal(RemoveSection(a,section_key(a,section)))
