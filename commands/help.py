import discord
from wiki_data import is_mod
from wiki_ui import PagedText

GENERAL="\n".join(["**/wiki view** — View a member's article","**/wiki create** — Create an article",
 "**/wiki random** — Random article","**/wiki search** — Search articles","**/wiki directory** — Alphabetical directory",
 "**/wiki home** — Homepage","**/wiki help** — Command directory"])
EDITING="\n".join(["**/wiki edit** — Edit a section","**/wiki addsection** — Add a section",
 "**/wiki removesection** — Remove a section","**/wiki renamesection** — Rename a section",
 "**/wiki image** — Add an image and caption","**/wiki infobox** — Edit profile fields",
 "**/wiki cite** — Add a reference","**/wiki category** — Assign a category",
 "**/wiki link** — Link another article","**/wiki color** — Color the embed of your wiki"])
HISTORY="\n".join(["**/wiki history** — Complete history","**/wiki revision** — Past version",
 "**/wiki compare** — Compare revisions","**/wiki revert** — Restore a revision",
 "**/wiki contributions** — Member contributions","**/wiki recent** — Recent revisions"])
COMMUNITY="\n".join(f"**/wiki community {name}** — {desc}" for name,desc in [
 ("talk","Discussion thread"),("watch","Watch article"),("unwatch","Stop watching"),
 ("featured","Featured article"),("trending","Most viewed"),("controversial","Most edited and reverted"),
 ("leaderboard","Contributor rankings"),("achievements","Achievements"),("report","Report content")])
MOD="\n".join(f"**/wiki mod {name}** — {desc}" for name,desc in [
 ("protect","Protect article"),("unprotect","Remove protection"),("restrict","Revoke editing"),
 ("unrestrict","Restore editing"),("delete","Delete article"),("restore","Recover article"),("setup","Configure this server")])

def register(wiki):
    @wiki.command(name="help",description="Display all available commands")
    async def help_command(interaction: discord.Interaction):
        pages=[f"## General commands\n{GENERAL}",f"## Article editing\n{EDITING}",
               f"## Article history\n{HISTORY}",f"## Community features\n{COMMUNITY}"]
        if is_mod(interaction.user.id): pages.append(f"## Moderation commands\n{MOD}")
        await interaction.response.send_message(view=PagedText("WikiYou · Help",pages),ephemeral=True)
