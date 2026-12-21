from discord import app_commands

from . import (
    view,
    help,
    create,
    home,
    edit,
    color
)


def register_commands(tree):

    wiki = app_commands.Group(

        name="wiki",

        description="The encyclopedia of your server",

        guild_only=True
    )

    for command in (

        view,
        help,
        create,
        home,
        edit,
        color
    ):

        command.register(wiki)

    tree.add_command(wiki)
