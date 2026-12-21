import re
import discord
from wiki_data import DEFAULT_COLOR,set_color,WikiError
from wiki_services import WikiModal,modal_input,own_article,changed

class ColorModal(WikiModal):
    def __init__(self,article):
        super().__init__(title="Customize your WikiYou")
        self.article=article
        self.value_input=modal_input(self,"Article color",f"#{article.color:06X}",7,True,placeholder="#FFC0CB or default")
    async def on_submit(self,interaction):
        if interaction.user.id!=self.article.user_id: raise WikiError("You can only customize your own wiki.")
        value=self.value_input.value.strip()
        if value.lower()=="default": color=DEFAULT_COLOR
        elif re.fullmatch(r"#?[0-9a-fA-F]{6}",value): color=int(value.lstrip("#"),16)
        else: raise WikiError("Use a HEX color such as #FFC0CB, or default.")
        article=set_color(interaction.guild_id,interaction.user,color)
        await changed(interaction,article,"Article color updated")

def register(wiki):
    @wiki.command(name="color",description="Color the embed of your wiki")
    async def color(interaction: discord.Interaction):
        await interaction.response.send_modal(ColorModal(own_article(interaction)))
