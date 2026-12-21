import random
import discord
from discord import ui
from wiki_data import open_article,open_by_id,server_articles,WikiError
from wiki_ui import divider,panel,safe,text,replace_article
from wiki_services import featured_article

class HomeView(ui.LayoutView):
    def __init__(self,guild):
        super().__init__(timeout=900)
        articles=server_articles(guild.id)
        edits=sum(a.revision for a in articles)
        featured=featured_article(guild.id)
        latest=sorted(articles,key=lambda a:a.created_at,reverse=True)[:5]
        recent="\n".join(f"• **{safe(a.name)}** — Revision {a.revision}" for a in latest)
        member_menu=ui.UserSelect(placeholder="Find a member's article...")
        async def browse(interaction):
            try:
                member=member_menu.values[0]
                if not isinstance(member,discord.Member):
                    member=await interaction.guild.fetch_member(member.id)
                await replace_article(interaction,open_article(member))
                self.stop()
            except WikiError as error:
                await interaction.response.send_message(str(error),ephemeral=True)
        member_menu.callback=browse
        random_button=ui.Button(label="Random article",emoji="🎲",style=discord.ButtonStyle.primary,disabled=not articles)
        refresh=ui.Button(label="Refresh")
        async def random_article(interaction):
            choices=server_articles(guild.id)
            if not choices:
                return await interaction.response.send_message("There are no wiki articles yet.",ephemeral=True)
            a=random.choice(choices)
            try:
                await replace_article(interaction,open_by_id(guild.id,a.user_id))
                self.stop()
            except WikiError as error:
                await interaction.response.send_message(str(error),ephemeral=True)
        async def refresh_home(interaction):
            await interaction.response.edit_message(view=HomeView(guild),attachments=[])
            self.stop()
        random_button.callback,refresh.callback=random_article,refresh_home
        blocks=[text("# WikiYou\n-# The unofficial encyclopedia of your server"),divider(),
                text(f"## Welcome to {safe(guild.name)}\n"
                     f"**{len(articles)}** articles  •  **{edits}** revisions"),divider()]
        if featured:
            blocks.extend([ui.Section(text(f"## Featured article\n**{safe(featured.name)}**\n"
                        f"-# {featured.views} views • {featured.revision} revisions"),
                        accessory=ui.Thumbnail(featured.avatar_url)),divider()])
        blocks.extend([text("## Recently created"+("\n"+recent if recent else "")),divider(),
                       text("## Explore the encyclopedia"),ui.ActionRow(member_menu),
                       ui.ActionRow(random_button,refresh),text("-# Start an article with /wiki create")])
        self.add_item(panel(*blocks))

def register(wiki):
    @wiki.command(name="home",description="View the WikiYou homepage")
    async def home(interaction: discord.Interaction):
        await interaction.response.send_message(view=HomeView(interaction.guild))
