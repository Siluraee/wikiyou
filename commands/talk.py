import discord
from wiki_data import require_article,set_thread,WikiError
from wiki_ui import safe

def register(wiki):
    @wiki.command(name="talk",description="Open a discussion thread about an article")
    async def talk(interaction: discord.Interaction,user: discord.Member):
        article=require_article(interaction.guild_id,user.id)
        if article.thread_id:
            thread=interaction.guild.get_thread(article.thread_id)
            if thread is None:
                try: thread=await interaction.guild.fetch_channel(article.thread_id)
                except discord.NotFound: thread=None
                except discord.Forbidden: raise WikiError("The existing discussion thread is not accessible.")
            if thread is not None:
                if not thread.permissions_for(interaction.user).view_channel:
                    raise WikiError("You do not have access to this article's discussion channel.")
                return await interaction.response.send_message(f"Discussion: {thread.mention}",ephemeral=True)
        if not isinstance(interaction.channel,discord.TextChannel):
            raise WikiError("Run this command in a regular text channel to create a discussion.")
        if not interaction.channel.permissions_for(interaction.user).create_public_threads:
            raise WikiError("You need permission to create public threads in this channel.")
        await interaction.response.defer(ephemeral=True)
        try:
            thread=await interaction.channel.create_thread(name=f"WikiYou · {article.name}"[:100],
                type=discord.ChannelType.public_thread,reason="WikiYou article discussion")
        except discord.Forbidden:
            raise WikiError("WikiYou needs Create Public Threads permission in this channel.")
        set_thread(interaction.guild_id,user.id,thread.id)
        await thread.send(f"Discuss the article **{safe(article.name)}** here.\nUse /wiki view to read it.",
                          allowed_mentions=discord.AllowedMentions.none())
        await interaction.followup.send(f"Discussion created: {thread.mention}",ephemeral=True)
