import discord
from discord import app_commands
from wiki_data import change
from wiki_services import WikiModal,modal_input,editable,section_key,section_autocomplete,changed

class EditModal(WikiModal):
    def __init__(self,article,section):
        super().__init__(title="Edit section")
        self.article,self.section=article,section
        self.body=modal_input(self,section,article.sections[section],required=False,long=True)
    async def on_submit(self,interaction):
        a=change(self.article.guild_id,self.article.user_id,interaction.user,self.section,
                 lambda article: article.sections.__setitem__(self.section,self.body.value.strip()),
                 expected=self.article.revision)
        await changed(interaction,a,f"Edited {self.section}",page=list(a.sections).index(self.section))

def register(wiki):
    @wiki.command(name="edit",description="Edit an existing section through a pop-up form")
    @app_commands.autocomplete(section=section_autocomplete)
    async def edit(interaction: discord.Interaction,user: discord.Member,section: str):
        article=editable(interaction,user)
        await interaction.response.send_modal(EditModal(article,section_key(article,section)))
