import discord
from wiki_data import set_watch

def register(wiki):
    @wiki.command(name="unwatch",description="Stop receiving edit notifications")
    async def unwatch(interaction: discord.Interaction,user: discord.Member):
        set_watch(interaction.guild_id,user.id,interaction.user.id,False)
        await interaction.response.send_message("You are no longer watching this article.",ephemeral=True)
