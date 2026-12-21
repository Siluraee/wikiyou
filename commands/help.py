import discord
from discord import ui

from wiki_ui import panel, divider, text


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

                    "-# The encyclopedia's "
                    "command directory"
                ),

                divider(),

                text(

                    "## Reading\n\n"

                    "**/wiki home**\n"

                    "Browse the server encyclopedia.\n\n"

                    "**/wiki view**\n"

                    "View a member's wiki article."
                ),

                divider(),

                text(

                    "## Contributing\n\n"

                    "**/wiki create**\n"

                    "Create a member's wiki article.\n\n"

                    "**/wiki edit**\n"

                    "Edit a section of a member's wiki."
                ),

                divider(),

                text(

                    "## Customization\n\n"

                    "**/wiki color**\n"

                    "Color the embed of your wiki."
                ),

                divider(),

                text(

                    "## Assistance\n\n"

                    "**/wiki help**\n"

                    "View the command directory."
                ),

                divider(),

                text(

                    "-# All articles, contributions, "

                    "and colors are saved."
                )
            )
        )

        await interaction.response.send_message(

            view=layout
        )
