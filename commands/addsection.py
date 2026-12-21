import discord
from wiki_data import change,WikiError
from wiki_services import WikiModal,modal_input,editable,bounded,changed

class AddSection(WikiModal):
    def __init__(self,article):
        super().__init__(title="Add a custom section")
        self.article=article
        self.name=modal_input(self,"Section title",limit=45)
        self.body=modal_input(self,"Section content",required=False,long=True)
    async def on_submit(self,interaction):
        name=bounded(self.name.value,45,"Section title")
        def transform(a):
            if len(a.sections)>=50: raise WikiError("An article can have up to 50 sections.")
            if any(key.casefold()==name.casefold() for key in a.sections): raise WikiError("That section already exists.")
            a.sections[name]=self.body.value.strip()
        a=change(self.article.guild_id,self.article.user_id,interaction.user,"Added section: "+name,
                 transform,expected=self.article.revision)
        await changed(interaction,a,f"Added {name}",page=list(a.sections).index(name))

def register(wiki):
    @wiki.command(name="addsection",description="Create a custom section")
    async def addsection(interaction: discord.Interaction,user: discord.Member):
        await interaction.response.send_modal(AddSection(editable(interaction,user)))
