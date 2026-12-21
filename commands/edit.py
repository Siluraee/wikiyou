import discord
from discord import app_commands, ui

from wiki_data import get_article, SECTIONS

from wiki_ui import ArticleView


class EditArticleModal(ui.Modal):

    def __init__(self, article, section):

        super().__init__(
            title=f"Edit {section}"
        )

        self.article = article
        self.section = section

        self.original_text = (
            article.sections[section]
        )

        self.article_input = ui.TextInput(

            style=discord.TextStyle.paragraph,

            default=self.original_text or None,

            placeholder=(
                "Write your contribution here..."
            ),

            max_length=2000,

            required=False
        )

        self.add_item(

            ui.Label(

                text=section,

                description=(
                    "Your changes will be saved "
                    "in the article's revision history."
                ),

                component=self.article_input
            )
        )


    async def on_submit(self, interaction):

        if (
            self.article.sections[self.section]
            != self.original_text
        ):

            await interaction.response.send_message(

                "Someone else edited this section. "
                "Please reopen it and try again.",

                ephemeral=True
            )

            return

        new_text = (
            self.article_input.value.strip()
        )

        if new_text != self.original_text:

            self.article.sections[self.section] = (
                new_text
            )

            self.article.record(

                interaction.user,

                self.section,

                before=self.original_text,

                after=new_text
            )

        page = list(

            self.article.sections

        ).index(self.section)

        await interaction.response.send_message(

            view=ArticleView(

                self.article,

                page
            ),

            ephemeral=True
        )


def register(wiki):

    @wiki.command(

        name="edit",

        description="Edit a section of a member's wiki"
    )

    @app_commands.describe(

        user="Whose wiki do you want to edit?",

        section="Which section do you want to edit?"
    )

    @app_commands.choices(

        section=[

            app_commands.Choice(

                name=section,

                value=section
            )

            for section in SECTIONS
        ]
    )

    async def edit(

        interaction: discord.Interaction,

        user: discord.Member,

        section: app_commands.Choice[str]
    ):

        article = get_article(

            interaction.guild_id,

            user.id
        )

        if article is None:

            await interaction.response.send_message(

                "This member doesn't have an article yet. "
                "Use `/wiki create` first.",

                ephemeral=True
            )

            return

        await interaction.response.send_modal(

            EditArticleModal(

                article,

                section.value
            )
        )
