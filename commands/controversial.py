import discord
from wiki_data import server_articles
from wiki_ui import ArticleDirectory

def register(wiki):
    @wiki.command(name="controversial",description="View articles with the most edits and reversions")
    async def controversial(interaction: discord.Interaction):
        articles=sorted(server_articles(interaction.guild_id),
                        key=lambda a:(-(a.revision+a.reverts),-a.reverts,a.name.casefold()))
        await interaction.response.send_message(view=ArticleDirectory("Most edited and reverted",articles,
            details=lambda a:f"{a.revision} revisions · {a.reverts} reversions"))
