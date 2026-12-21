import discord
from wiki_data import require_mod,set_restriction,audit
from wiki_services import background,log_event
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="unrestrict",description="Restore a member's editing privileges")
    async def unrestrict(interaction: discord.Interaction,user: discord.Member):
        require_mod(interaction.user.id)
        set_restriction(interaction.guild_id,user.id,False)
        audit(interaction.guild_id,interaction.user.id,"Editing restriction removed",user.id)
        background(log_event(interaction.client,interaction.guild_id,
            f"WikiYou editing restriction removed: {user.id} by {interaction.user.id}"))
        await interaction.response.send_message(f"Editing restored for **{safe(user.display_name)}**.",ephemeral=True)
