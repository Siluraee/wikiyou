import discord
from discord import app_commands
from wiki_data import change,WikiError
from wiki_services import WikiModal,modal_input,editable,bounded,section_key,section_autocomplete,changed

class RenameSection(WikiModal):
    def __init__(self,article,section):
        super().__init__(title="Rename a section")
        self.article,self.section=article,section
        self.name=modal_input(self,"New section title",section,limit=45)
    async def on_submit(self,interaction):
        name=bounded(self.name.value,45,"Section title")
        def transform(a):
            if any(key.casefold()==name.casefold() and key!=self.section for key in a.sections):
                raise WikiError("That section title already exists.")
            a.sections={name if k==self.section else k:v for k,v in a.sections.items()}
        a=change(self.article.guild_id,self.article.user_id,interaction.user,"Renamed section: "+self.section,
                 transform,expected=self.article.revision)
        await changed(interaction,a,f"Renamed section to {name}",page=list(a.sections).index(name))

def register(wiki):
    @wiki.command(name="renamesection",description="Rename a section")
    @app_commands.autocomplete(section=section_autocomplete)
    async def renamesection(interaction: discord.Interaction,user: discord.Member,section: str):
        a=editable(interaction,user)
        await interaction.response.send_modal(RenameSection(a,section_key(a,section)))
