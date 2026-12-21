import random

import discord
from discord import ui

from wiki_data import open_article, server_articles

from wiki_ui import (
    ArticleView,
    divider,
    panel,
    safe,
    text
)


class HomeView(ui.LayoutView):

    def __init__(self, guild):

        super().__init__(timeout=900)

        self.guild = guild

        articles = server_articles(guild.id)

        edits = sum(
            article.revision
            for article in articles
        )

        featured = max(
            articles,
            key=lambda article: article.views,
            default=None
        )

        # RECENT ARTICLES

        latest = "\n".join(

            f"• **{safe(article.name)}** — "
            f"Revision {article.revision}"

            for article in articles[-5:][::-1]

        ) or (
            "*No articles yet. "
            "Use /wiki create to begin.*"
        )

        # MEMBER SELECTION

        member_select = ui.UserSelect(
            placeholder="Find a member's article..."
        )

        async def browse(interaction):

            member = member_select.values[0]

            if not isinstance(member, discord.Member):

                member = await interaction.guild.fetch_member(
                    member.id
                )

            await interaction.response.edit_message(

                view=ArticleView(
                    open_article(member)
                )
            )

            self.stop()

        member_select.callback = browse

        # HOMEPAGE BUTTONS

        random_button = ui.Button(
            label="Random article",
            emoji="🎲",
            style=discord.ButtonStyle.primary,
            disabled=not articles,
        )

        refresh_button = ui.Button(
            label="Refresh",
            style=discord.ButtonStyle.secondary
        )

        async def random_article(interaction):

            article = random.choice(
                server_articles(guild.id)
            )

            article.views += 1

            await interaction.response.edit_message(
                view=ArticleView(article)
            )

            self.stop()

        async def refresh(interaction):

            await interaction.response.edit_message(
                view=HomeView(guild)
            )

            self.stop()

        random_button.callback = random_article
        refresh_button.callback = refresh

        # FEATURED ARTICLE

        featured_text = (

            f"**{safe(featured.name)}**\n"

            f"-# {featured.views} views • "
            f"{featured.revision} revisions"

            if featured

            else (
                "*The server's stories are "
                "waiting to be written.*"
            )
        )

        featured_content = text(
            f"## Featured article\n"
            f"{featured_text}"
        )

        if featured:

            featured_content = ui.Section(

                featured_content,

                accessory=ui.Thumbnail(
                    featured.avatar_url
                ),
            )

        # HOMEPAGE LAYOUT

        self.add_item(

            panel(

                text(
                    "# WikiYou\n"
                    "-# The unofficial encyclopedia "
                    "of your server"
                ),

                divider(),

                text(
                    f"## Welcome to {safe(guild.name)}\n"

                    "Discover the biographies, legends, "
                    "and inside jokes written by your "
                    "community.\n\n"

                    f"**{len(articles)}** articles  •  "
                    f"**{edits}** revisions"
                ),

                divider(),

                featured_content,

                divider(),

                text(
                    f"## Recently created\n"
                    f"{latest}"
                ),

                divider(),

                text(
                    "## Explore the encyclopedia"
                ),

                ui.ActionRow(
                    member_select
                ),

                ui.ActionRow(
                    random_button,
                    refresh_button
                ),

                text(
                    "-# Start an article with /wiki create "
                    "• Fictional server lore"
                ),
            )
        )


def register(wiki):

    @wiki.command(
        name="home",
        description="Open this server's WikiYou homepage"
    )

    async def home(
        interaction: discord.Interaction
    ):

        await interaction.response.send_message(
            view=HomeView(interaction.guild)
        )
