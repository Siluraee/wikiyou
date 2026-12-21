import discord
from discord import app_commands, ui

from wiki_data import create_article, get_article
from wiki_ui import ArticleView


class CreateArticle(ui.Modal):

    def __init__(self, member):

        super().__init__(
            title="Create a WikiYou article"
        )

        self.member = member

        self.occupation = ui.TextInput(
            placeholder="e.g. Professional yapper",
            required=False,
            max_length=80,
        )

        self.introduction = ui.TextInput(
            style=discord.TextStyle.paragraph,

            placeholder=(
                "Introduce this member in the "
                "fictional encyclopedia..."
            ),

            max_length=2000,
        )

        self.add_item(

            ui.Label(
                text="Occupation or title",
                component=self.occupation
            )
        )

        self.add_item(

            ui.Label(
                text="Introduction",
                component=self.introduction
            )
        )

    async def on_submit(self, interaction):

        article, created = create_article(
            self.member,
            interaction.user,
            self.occupation.value,
            self.introduction.value,
        )

        if not created:

            await interaction.response.send_message(
                view=ArticleView(article),
                ephemeral=True
            )

            return

        await interaction.response.send_message(
            view=ArticleView(article)
        )


def register(wiki):

    @wiki.command(
        name="create",
        description="Create a fictional article for a server member"
    )

    @app_commands.describe(
        user="Who should the article be about?"
    )

    async def create(
        interaction: discord.Interaction,
        user: discord.Member
    ):

        existing = get_article(
            interaction.guild_id,
            user.id
        )

        if existing:

            await interaction.response.send_message(
                view=ArticleView(existing),
                ephemeral=True
            )

            return

        await interaction.response.send_modal(
            CreateArticle(user)
        )
