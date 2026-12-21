from importlib import import_module
from discord import app_commands

GENERAL=("view","create","random","search","directory","home","help")
EDITING=("edit","addsection","removesection","renamesection","image","infobox","cite","category","link","color")
HISTORY=("history","revision","compare","revert","contributions","recent")
COMMUNITY=("talk","watch","unwatch","featured","trending","controversial","leaderboard","achievements","report")
MODERATION=("protect","unprotect","restrict","unrestrict","delete","restore","setup")

def register_commands(tree):
    wiki=app_commands.Group(name="wiki",description="The encyclopedia of your server",guild_only=True)
    community=app_commands.Group(name="community",description="Community features")
    moderation=app_commands.Group(name="mod",description="WikiYou moderation")
    for names,group in ((GENERAL+EDITING+HISTORY,wiki),(COMMUNITY,community),(MODERATION,moderation)):
        for name in names:
            import_module(f".{name}",__package__).register(group)
    wiki.add_command(community)
    wiki.add_command(moderation)
    tree.add_command(wiki)
    return wiki
