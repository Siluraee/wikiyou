import os
import discord
from discord import app_commands, ui
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN") or os.getenv("TOKEN")
GUILD_ID = os.getenv("GUILD_ID")

# Article accent color
COLOR = discord.Color(0xD8D8D8)


def sample_article(member):
    name = discord.utils.escape_markdown(member.display_name)

    return {
        "Overview": (
            f"**{name}** is a legendary figure within the fictional "
            "history of the server.\n\n"
            "Their contributions to server culture have been "
            "extensively documented by anonymous historians."
        ),

        "Early life": (
            f"The origins of **{name}** remain largely undocumented. "
            "According to server folklore, they first appeared "
            "under mysterious circumstances.\n\n"
            "*Citation needed.*"
        ),

        "Career": (
            "Beginning in 2026, they pursued a successful career "
            "in professional yapping and unnecessary commentary."
        ),

        "Historical incidents": (
            "### The Great Yapping Incident\n"
            "An important event in fictional server history.\n\n"
            "Historians continue to debate its significance."
        ),

        "Achievements": (
            "- Professional Yapper Award\n"
            "- Certified Server Resident\n"
            "- Honorary Master of Nonsense"
        ),

        "Trivia": (
            "- Allegedly possesses supernatural abilities.\n"
            "- Has never lost an imaginary argument.\n"
            "- Occasionally goes outside."
        ),

        "References": (
            "1. Fictional server archives.\n"
            "2. Anonymous historians.\n"
            "3. Trust me bro."
        )
    }


class EditModal(ui.Modal):

    def __init__(self, article_view):
        super().__init__(title="Edit Wiki Article")

        self.article_view = article_view
        self.section_name = article_view.section_name

        self.article_text = ui.TextInput(
            label=self.section_name,
            style=discord.TextStyle.paragraph,
            default=article_view.sections[self.section_name],
            placeholder="Write your changes here...",
            max_length=2000,
            required=True
        )

        self.add_item(self.article_text)

    async def on_submit(self, interaction: discord.Interaction):

        updated_sections = self.article_view.sections.copy()

        updated_sections[self.section_name] = (
            self.article_text.value
        )

        updated_view = ArticleView(
            member=self.article_view.member,
            sections=updated_sections,
            page=self.article_view.page,
            revision=self.article_view.revision + 1,
            preview=True
        )

        await interaction.response.send_message(
            view=updated_view,
            ephemeral=True
        )


class ArticleView(ui.LayoutView):

    def __init__(
        self,
        member,
        sections=None,
        page=0,
        revision=1,
        preview=False
    ):
        super().__init__(timeout=900)

        self.member = member
        self.sections = (
            sections.copy()
            if sections is not None
            else sample_article(member)
        )

        self.section_names = list(self.sections.keys())
        self.page = page
        self.revision = revision
        self.preview = preview
        self.section_name = self.section_names[page]

        self.build_article()

    def build_article(self):

        name = discord.utils.escape_markdown(
            self.member.display_name
        )

        container = ui.Container(
            accent_colour=COLOR
        )

        # WikiYou branding

        container.add_item(
            ui.TextDisplay(
                "# WikiYou\n"
                "-# The free encyclopedia of your server."
            )
        )

        container.add_item(ui.Separator())

        # Member information and avatar

        header = ui.Section(
            ui.TextDisplay(
                f"# {name}\n"
                "-# Fictional server biography\n\n"
                "**Occupation:** Professional yapper\n"
                "**Affiliation:** Server resident\n"
                "**Status:** Active"
            ),
            accessory=ui.Thumbnail(
                str(self.member.display_avatar.with_size(256).url)
            )
        )

        container.add_item(header)
        container.add_item(ui.Separator())

        # Section selection dropdown

        section_select = ui.Select(
            placeholder="Navigate article...",
            options=[
                discord.SelectOption(
                    label=section,
                    value=str(index),
                    default=index == self.page
                )
                for index, section in enumerate(
                    self.section_names
                )
            ]
        )

        async def select_callback(interaction):
            await self.change_page(
                interaction,
                int(section_select.values[0])
            )

        section_select.callback = select_callback

        container.add_item(
            ui.ActionRow(section_select)
        )

        # Article content

        container.add_item(
            ui.TextDisplay(
                f"## {self.section_name}\n\n"
                f"{self.sections[self.section_name]}"
            )
        )

        container.add_item(ui.Separator())

        # Article footer

        status = (
            "Private edit preview"
            if self.preview
            else "Sample article"
        )

        container.add_item(
            ui.TextDisplay(
                f"-# {status} • Revision #{self.revision}\n"
                f"-# Section {self.page + 1} of "
                f"{len(self.section_names)}"
            )
        )

        # Navigation buttons

        previous = ui.Button(
            label="◀",
            style=discord.ButtonStyle.secondary,
            disabled=self.page == 0
        )

        next_button = ui.Button(
            label="▶",
            style=discord.ButtonStyle.secondary,
            disabled=(
                self.page == len(self.section_names) - 1
            )
        )

        edit = ui.Button(
            label="Edit",
            emoji="✏️",
            style=discord.ButtonStyle.primary
        )

        history = ui.Button(
            label="History",
            style=discord.ButtonStyle.secondary
        )

        async def previous_callback(interaction):
            await self.change_page(
                interaction,
                self.page - 1
            )

        async def next_callback(interaction):
            await self.change_page(
                interaction,
                self.page + 1
            )

        async def edit_callback(interaction):
            await interaction.response.send_modal(
                EditModal(self)
            )

        async def history_callback(interaction):

            history_view = ui.LayoutView()

            history_container = ui.Container(
                ui.TextDisplay(
                    f"## Revision history — {name}\n"
                    "-# Sample revision history"
                ),
                ui.Separator(),
                ui.TextDisplay(
                    "**Revision #1**\n"
                    "Sample article created.\n"
                    "-# WikiYou"
                ),
                accent_colour=COLOR
            )

            history_view.add_item(history_container)

            await interaction.response.send_message(
                view=history_view,
                ephemeral=True
            )

        previous.callback = previous_callback
        next_button.callback = next_callback
        edit.callback = edit_callback
        history.callback = history_callback

        container.add_item(
            ui.ActionRow(
                previous,
                next_button,
                edit,
                history
            )
        )

        self.add_item(container)

    async def change_page(self, interaction, page):

        new_view = ArticleView(
            member=self.member,
            sections=self.sections,
            page=page,
            revision=self.revision,
            preview=self.preview
        )

        await interaction.response.edit_message(
            view=new_view
        )

        self.stop()


# Bot setup

class WikiYou(discord.Client):

    def __init__(self):
        super().__init__(
            intents=discord.Intents.default(),
            allowed_mentions=discord.AllowedMentions.none()
        )

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):

        self.tree.add_command(wiki)

        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)

        else:
            await self.tree.sync()

        print("WikiYou commands synchronized.")

    async def on_ready(self):
        print(f"WikiYou is online as {self.user}")


wiki = app_commands.Group(
    name="wiki",
    description="The WikiYou encyclopedia"
)


@wiki.command(
    name="view",
    description="Preview a member's WikiYou article"
)
@app_commands.guild_only()
@app_commands.describe(user="Whose article do you want to view?")
async def wiki_view(
    interaction: discord.Interaction,
    user: discord.Member
):

    await interaction.response.send_message(
        view=ArticleView(user)
    )


@wiki.command(
    name="help",
    description="View WikiYou commands"
)
async def wiki_help(interaction: discord.Interaction):

    view = ui.LayoutView()

    container = ui.Container(
        ui.TextDisplay(
            "# WikiYou — Commands\n"
            "-# Visual testing edition"
        ),

        ui.Separator(),

        ui.TextDisplay(
            "**`/wiki view @user`**\n"
            "Preview a member's article.\n\n"
            "**`/wiki help`**\n"
            "Display available commands."
        ),

        accent_colour=COLOR
    )

    view.add_item(container)

    await interaction.response.send_message(view=view)


if not TOKEN:
    raise RuntimeError("Missing Discord bot token.")

bot = WikiYou()
bot.run(TOKEN)
