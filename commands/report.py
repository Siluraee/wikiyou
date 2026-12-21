import discord
from wiki_data import report
from wiki_services import bounded,background,log_event

def register(wiki):
    @wiki.command(name="report",description="Report inappropriate article content")
    async def report_article(interaction: discord.Interaction,user: discord.Member,reason: str):
        reason=bounded(reason,1000,"Report reason")
        number=report(interaction.guild_id,user.id,interaction.user.id,reason)
        background(log_event(interaction.client,interaction.guild_id,
                             f"WikiYou report #{number}\nArticle ID: {user.id}\nReporter ID: {interaction.user.id}\nReason: {reason}"))
        await interaction.response.send_message(f"Report #{number} has been recorded for WikiYou moderation.",ephemeral=True)
