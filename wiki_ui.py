import discord
from discord import ui

from wiki_data import DEFAULT_COLOR


ACCENT = discord.Color(DEFAULT_COLOR)


def safe(value):

    value = " ".join(
        str(value).split()
    )

    return discord.utils.escape_markdown(
        discord.utils.escape_mentions(value)
    )


def panel(*children, color=None):

    accent = (

        ACCENT

        if color is None

        else discord.Color(color)
    )

    return ui.Container(

        *children,

        accent_colour=accent
    )


def text(content):

    return ui.TextDisplay(content)


def divider():

    return ui.Separator(
        spacing=discord.SeparatorSpacing.small
    )


class ArticleView(ui.LayoutView):

    def __init__(self, article, page=0):

        super().__init__(timeout=900)

        self.article = article
        self.page = page

        self.names = list(
            article.sections
        )

        self.section = self.names[page]

        self.build()


    def build(self):

        article = self.article

        name = safe(article.name)

        status = (

            "Sample article"

            if article.preview

            else "Community article"
        )

        body = article.sections[self.section] or (

            "*This section has not been written yet.*"

            "\n\nUse `/wiki edit` to contribute."
        )

        # CONTENTS MENU

        section_menu = ui.Select(

            placeholder="Contents — select a section",

            options=[

                discord.SelectOption(

                    label=section,
                    value=str(index),

                    default=index == self.page
                )

                for index, section in enumerate(
                    self.names
                )
            ]
        )

        async def choose(interaction):

            await self.navigate(

                interaction,

                int(section_menu.values[0])
            )

        section_menu.callback = choose

        # NAVIGATION BUTTONS

        previous = ui.Button(

            label="◀",

            disabled=self.page == 0,

            style=discord.ButtonStyle.secondary,
        )

        following = ui.Button(

            label="▶",

            disabled=(
                self.page == len(self.names) - 1
            ),

            style=discord.ButtonStyle.secondary,
        )

        history = ui.Button(

            label="History",

            style=discord.ButtonStyle.secondary
        )

        home = ui.Button(

            label="Home",

            emoji="🏠",

            style=discord.ButtonStyle.secondary
        )

        async def go_previous(interaction):

            await self.navigate(

                interaction,

                self.page - 1
            )

        async def go_next(interaction):

            await self.navigate(

                interaction,

                self.page + 1
            )

        async def show_history(interaction):

            await interaction.response.send_message(

                view=HistoryView(article),

                ephemeral=True
            )

        async def go_home(interaction):

            from commands.home import HomeView

            await interaction.response.edit_message(

                view=HomeView(interaction.guild)
            )

            self.stop()

        previous.callback = go_previous
        following.callback = go_next

        history.callback = show_history
        home.callback = go_home

        # ARTICLE DESIGN

        self.add_item(

            panel(

                text(

                    "# WikiYou\n"

                    "-# The unofficial encyclopedia "
                    "of your server"
                ),

                divider(),

                ui.Section(

                    text(

                        f"# {name}\n"

                        "-# People  /  Server members\n\n"

                        f"**Occupation:** "
                        f"{safe(article.occupation)}\n"

                        "**Affiliation:** Server member\n"

                        f"**Article:** {status}"
                    ),

                    accessory=ui.Thumbnail(

                        article.avatar_url,

                        description="Member avatar"
                    )
                ),

                divider(),

                text("## Contents"),

                ui.ActionRow(section_menu),

                divider(),

                text(

                    f"## {self.section}\n\n"

                    f"{body}"
                ),

                divider(),

                text(

                    f"-# {status} • "

                    f"Revision {article.revision} • "

                    f"{article.contributors} contributors • "

                    f"{article.views} views\n"

                    f"-# Section {self.page + 1} "

                    f"of {len(self.names)} • "

                    "Fictional server lore"
                ),

                ui.ActionRow(

                    previous,
                    following,
                    history,
                    home
                ),

                color=article.color,
            )
        )


    async def navigate(self, interaction, page):

        if not 0 <= page < len(self.names):

            await interaction.response.defer()

            return

        await interaction.response.edit_message(

            view=ArticleView(

                self.article,

                page
            )
        )

        self.stop()


class HistoryView(ui.LayoutView):

    def __init__(self, article):

        super().__init__(timeout=300)

        blocks = [

            text(

                "# Revision history\n"

                f"-# {safe(article.name)} • "

                f"{article.revision} revisions"
            ),

            divider(),
        ]

        recent = list(

            enumerate(

                article.history,

                start=1
            )

        )[-8:]

        for index, revision in reversed(recent):

            blocks.append(

                text(

                    f"**Revision #{index} — "

                    f"{safe(revision.section)}**\n"

                    f"-# {safe(revision.editor_name)} • "

                    f"<t:{revision.timestamp}:R>"
                )
            )

        if not article.history:

            blocks.append(

                text(

                    "*No revisions have been "
                    "recorded yet.*"
                )
            )

        self.add_item(

            panel(

                *blocks,

                color=article.color
            )
        )
