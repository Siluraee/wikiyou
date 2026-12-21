import discord
from discord import app_commands

from wiki_data import open_article
from wiki_ui import ArticleView


def register(wiki):

    @wiki.command(
        name="view",
        description="Read a member's WikiYou article"
    )

    @app_commands.describe(
        user="Choose a server member"
    )

    async def view(
        interaction: discord.Interaction,
        user: discord.Member
    ):

        article = open_article(user)

        await interaction.response.send_message(
            view=ArticleView(article)
        )
