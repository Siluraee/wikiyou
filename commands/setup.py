import discord
from discord import app_commands
from wiki_data import require_mod,settings,configure,audit,recent_reports,WikiError
from wiki_ui import safe,PagedText
from wiki_services import background,log_event

def register(wiki):
    @wiki.command(name="setup",description="Configure logging, permissions, and server settings")
    @app_commands.choices(editing=[
        app_commands.Choice(name="Everyone can edit",value="everyone"),
        app_commands.Choice(name="Article owners and WikiYou moderators",value="owners"),
        app_commands.Choice(name="WikiYou moderators only",value="moderators")])
    async def setup(interaction: discord.Interaction,log_channel: discord.TextChannel | None=None,
                    editing: app_commands.Choice[str] | None=None,
                    disable_logging: bool=False):
        require_mod(interaction.user.id)
        if log_channel and disable_logging: raise WikiError("Choose a log channel or disable logging, not both.")
        updates={}
        if log_channel:
            bot_member=interaction.guild.me
            permissions=log_channel.permissions_for(bot_member)
            if not permissions.view_channel or not permissions.send_messages:
                raise WikiError("WikiYou needs View Channel and Send Messages in the log channel.")
            updates["log_channel"]=log_channel.id
        if disable_logging: updates["log_channel"]=None
        if editing: updates["edit_mode"]=editing.value
        config=configure(interaction.guild_id,**updates) if updates else settings(interaction.guild_id)
        if updates:
            audit(interaction.guild_id,interaction.user.id,"Server settings updated")
            background(log_event(interaction.client,interaction.guild_id,
                                 f"WikiYou settings updated by {interaction.user.id}."))
        pages=[f"**Logging:** "+(f"<#{config['log_channel']}>" if config["log_channel"] else "Disabled")+
               f"\n**Editing:** {config['edit_mode']}\n**Moderation access:** Fixed user ID allowlist"]
        for report in recent_reports(interaction.guild_id):
            pages.append(f"## Report #{report['id']}\n**Article ID:** {report['article_id']}\n"
                         f"**Reporter ID:** {report['reporter_id']}\n**Reason:** {safe(report['reason'])}")
        await interaction.response.send_message(view=PagedText("WikiYou settings",pages),ephemeral=True)
