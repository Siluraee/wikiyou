import re

import discord
from discord import ui

from wiki_data import get_article, DEFAULT_COLOR
from wiki_ui import ArticleView


class ColorModal(ui.Modal):

    def __init__(self, article):

        super().__init__(
            title="Customize your WikiYou"
        )

        self.article = article

        self.color_input = ui.TextInput(

            default=f"#{article.color:06X}",

            placeholder="#FFC0CB",

            max_length=7,

            required=True
        )

        self.add_item(

            ui.Label(

                text="Article color",

                description=(
                    "Enter a HEX color or type default."
                ),

                component=self.color_input
            )
        )


    async def on_submit(self, interaction):

        if interaction.user.id != self.article.user_id:

            await interaction.response.send_message(

                "You can only customize your own wiki.",

                ephemeral=True
            )

            return

        value = self.color_input.value.strip()

        if value.lower() == "default":

            color = DEFAULT_COLOR

        elif re.fullmatch(
            r"#?[0-9a-fA-F]{6}",
            value
        ):

            color = int(
                value.lstrip("#"),
                16
            )

        else:

            await interaction.response.send_message(

                "Invalid HEX color. Use a color "
                "such as `#FFC0CB`.",

                ephemeral=True
            )

            return

        previous_color = self.article.color

        if color != previous_color:

            self.article.color = color

            self.article.record(

                interaction.user,

                "Article color updated",

                before=f"#{previous_color:06X}",

                after=f"#{color:06X}"
            )

        await interaction.response.send_message(

            view=ArticleView(self.article),

            ephemeral=True
        )


def register(wiki):

    @wiki.command(

        name="color",

        description="Color the embed of your wiki"
    )

    async def color(
        interaction: discord.Interaction
    ):

        article = get_article(

            interaction.guild_id,

            interaction.user.id
        )

        if article is None:

            await interaction.response.send_message(

                "You don't have a wiki article yet. "
                "Create one using `/wiki create` first.",

                ephemeral=True
            )

            return

        await interaction.response.send_modal(

            ColorModal(article)
        )
