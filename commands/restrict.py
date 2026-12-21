import discord
from wiki_data import require_mod,set_restriction,audit
from wiki_services import background,log_event
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="restrict",description="Revoke a member's editing privileges")
    async def restrict(interaction: discord.Interaction,user: discord.Member):
        require_mod(interaction.user.id)
        set_restriction(interaction.guild_id,user.id,True)
        audit(interaction.guild_id,interaction.user.id,"Editing restricted",user.id)
        background(log_event(interaction.client,interaction.guild_id,
            f"WikiYou editing restricted: {user.id} by {interaction.user.id}"))
        await interaction.response.send_message(f"Editing restricted for **{safe(user.display_name)}**.",ephemeral=True)
