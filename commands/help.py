import discord
from discord import ui

from wiki_ui import divider, panel, text


def register(wiki):

    @wiki.command(
        name="help",
        description="Browse WikiYou commands"
    )

    async def help_command(
        interaction: discord.Interaction
    ):

        layout = ui.LayoutView()

        layout.add_item(

            panel(

                text(
                    "# WikiYou • Help\n"
                    "-# The encyclopedia's command directory"
                ),

                divider(),

                text(
                    "## Reading\n"

                    "**/wiki home** — Browse the encyclopedia.\n"

                    "**/wiki view** — Read a member's article."
                ),

                divider(),

                text(
                    "## Contributing\n"

                    "**/wiki create** — Start a new article.\n"

                    "**Edit article** — Contribute to a section.\n"

                    "**History** — Review recorded changes."
                ),

                divider(),

                text(
                    "**/wiki help** — Open this guide.\n"

                    "-# Visual testing edition • "
                    "Fictional server lore"
                ),
            )
        )

        await interaction.response.send_message(
            view=layout
        )
