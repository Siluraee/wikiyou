import discord
from wiki_data import change
from wiki_services import WikiModal,modal_input,editable,changed

class Infobox(WikiModal):
    def __init__(self,article):
        super().__init__(title="Edit article infobox")
        self.article=article
        info=article.extras.get("infobox",{})
        self.occupation=modal_input(self,"Occupation",article.occupation,80,False)
        self.aliases=modal_input(self,"Aliases",info.get("Aliases",""),80,False)
        self.status=modal_input(self,"Status",info.get("Status",""),80,False)
        self.affiliation=modal_input(self,"Affiliation",info.get("Affiliation",""),80,False)
    async def on_submit(self,interaction):
        def transform(a):
            a.occupation=self.occupation.value.strip()
            a.extras["infobox"]={"Aliases":self.aliases.value.strip(),"Status":self.status.value.strip(),
                                "Affiliation":self.affiliation.value.strip()}
        a=change(self.article.guild_id,self.article.user_id,interaction.user,"Infobox edited",transform,
                 expected=self.article.revision)
        await changed(interaction,a,"Infobox edited")

def register(wiki):
    @wiki.command(name="infobox",description="Customize occupation, aliases, status and affiliation")
    async def infobox(interaction: discord.Interaction,user: discord.Member):
        await interaction.response.send_modal(Infobox(editable(interaction,user)))
