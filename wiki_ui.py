from copy import deepcopy

import discord
from discord import ui


ACCENT = discord.Color(0xB8A9CE)


def safe(text):

    text = " ".join(str(text).split())

    return discord.utils.escape_markdown(
        discord.utils.escape_mentions(text)
    )


def panel(*children):

    return ui.Container(
        *children,
        accent_colour=ACCENT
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
        self.names = list(article.sections)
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
            "*This section has not been written yet. "
            "Select Edit to contribute.*"
        )

        # SECTION NAVIGATION

        section_menu = ui.Select(
            placeholder="Contents — select a section",

            options=[
                discord.SelectOption(
                    label=section,
                    value=str(index),
                    default=index == self.page,
                )

                for index, section in enumerate(
                    self.names
                )
            ],
        )

        async def choose(interaction):

            await self.navigate(
                interaction,
                int(section_menu.values[0])
            )

        section_menu.callback = choose

        # BUTTONS

        previous = ui.Button(
            label="◀",
            disabled=self.page == 0,
            style=discord.ButtonStyle.secondary,
        )

        following = ui.Button(
            label="▶",
            disabled=self.page == len(self.names) - 1,
            style=discord.ButtonStyle.secondary,
        )

        edit = ui.Button(
            label="Edit article",
            emoji="✏️",
            style=discord.ButtonStyle.primary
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

        # BUTTON CALLBACKS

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

        async def edit_article(interaction):

            await interaction.response.send_modal(
                EditSection(self)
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
        edit.callback = edit_article
        history.callback = show_history
        home.callback = go_home

        # ARTICLE LAYOUT

        self.add_item(

            panel(

                # Branding

                text(
                    "# WikiYou\n"
                    "-# The unofficial encyclopedia "
                    "of your server"
                ),

                divider(),

                # Profile information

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
                    ),
                ),

                divider(),

                # Contents

                text("## Contents"),

                ui.ActionRow(section_menu),

                divider(),

                # Article section

                text(
                    f"## {self.section}\n"
                    f"{body}"
                ),

                divider(),

                # Footer

                text(
                    f"-# {status} • "
                    f"Revision {article.revision} • "
                    f"{article.contributors} contributors • "
                    f"{article.views} views\n"

                    f"-# Section {self.page + 1} "
                    f"of {len(self.names)} • "
                    "Fictional server lore"
                ),

                # Interactive controls

                ui.ActionRow(
                    previous,
                    following,
                    edit,
                    history,
                    home
                ),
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


# ARTICLE EDITOR


class EditSection(ui.Modal):

    def __init__(self, origin):

        super().__init__(
            title=f"Edit {origin.section}"
        )

        self.origin = origin

        self.original_text = (
            origin.article.sections[origin.section]
        )

        self.content = ui.TextInput(
            style=discord.TextStyle.paragraph,
            default=self.original_text or None,

            placeholder=(
                "Write a section of fictional server lore..."
            ),

            max_length=2000,
        )

        self.add_item(

            ui.Label(
                text=origin.section,

                description=(
                    "Changes to created articles are "
                    "visible to other members."
                ),

                component=self.content,
            )
        )

    async def on_submit(self, interaction):

        article = self.origin.article
        section = self.origin.section

        # Avoid overwriting simultaneous edits

        if article.sections[section] != self.original_text:

            await interaction.response.send_message(
                "This section was changed while you were "
                "editing. Reopen the article and try again.",
                ephemeral=True,
            )

            return

        if article.preview:
            article = deepcopy(article)

        article.sections[section] = (
            self.content.value.strip()
        )

        article.record(
            interaction.user,
            section
        )

        updated = ArticleView(
            article,
            self.origin.page
        )

        if article.preview:

            await interaction.response.send_message(
                view=updated,
                ephemeral=True
            )

        else:

            await interaction.response.edit_message(
                view=updated
            )

            self.origin.stop()


# REVISION HISTORY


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
                    "*No revisions recorded "
                    "for this sample article.*"
                )
            )

        self.add_item(
            panel(*blocks)
        )
