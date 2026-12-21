import os
import json
import sqlite3

from contextlib import contextmanager
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone


DATABASE = Path(
    os.getenv(
        "WIKI_DATABASE_PATH",
        str(Path(__file__).resolve().parent / "wikiyou.db")
    )
)

DEFAULT_COLOR = 0xB8A9CE


SECTIONS = (
    "Overview",
    "Early life",
    "Career",
    "Historical incidents",
    "Achievements",
    "Trivia",
    "References",
)


@contextmanager
def database_connection():

    DATABASE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        str(DATABASE),
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    try:
        with connection:
            yield connection

    finally:
        connection.close()


@dataclass
class Revision:

    editor_id: int
    editor_name: str
    section: str
    timestamp: int

    before: str = ""
    after: str = ""


@dataclass
class Article:

    guild_id: int
    user_id: int

    name: str
    avatar_url: str
    occupation: str

    sections: dict[str, str]

    preview: bool = False
    views: int = 0

    color: int = DEFAULT_COLOR

    history: list[Revision] = field(
        default_factory=list
    )

    def record(
        self,
        editor,
        section,
        before="",
        after=""
    ):

        self.history.append(

            Revision(
                editor_id=editor.id,
                editor_name=editor.display_name,
                section=section,

                timestamp=int(
                    datetime.now(
                        timezone.utc
                    ).timestamp()
                ),

                before=before,
                after=after,
            )
        )

        save_article(self)

    def add_view(self):

        self.views += 1

        save_article(self)

    @property
    def revision(self):

        return len(self.history)

    @property
    def contributors(self):

        return len({
            revision.editor_id

            for revision in self.history
        })


ARTICLES: dict[tuple[int, int], Article] = {}


def initialize_database():

    with database_connection() as connection:

        connection.execute("""

            CREATE TABLE IF NOT EXISTS articles (

                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,

                name TEXT NOT NULL,
                avatar_url TEXT NOT NULL,
                occupation TEXT NOT NULL,

                sections TEXT NOT NULL,
                history TEXT NOT NULL,

                views INTEGER NOT NULL DEFAULT 0,

                color INTEGER NOT NULL DEFAULT 12102094,

                PRIMARY KEY (guild_id, user_id)
            )

        """)


def save_article(article):

    if article.preview:
        return

    sections_json = json.dumps(
        article.sections,
        ensure_ascii=False
    )

    history_json = json.dumps(
        [
            asdict(revision)

            for revision in article.history
        ],

        ensure_ascii=False
    )

    with database_connection() as connection:

        connection.execute("""

            INSERT INTO articles (

                guild_id,
                user_id,
                name,
                avatar_url,
                occupation,
                sections,
                history,
                views,
                color

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(guild_id, user_id)
            DO UPDATE SET

                name = excluded.name,
                avatar_url = excluded.avatar_url,
                occupation = excluded.occupation,
                sections = excluded.sections,
                history = excluded.history,
                views = excluded.views,
                color = excluded.color

        """, (

            article.guild_id,
            article.user_id,

            article.name,
            article.avatar_url,
            article.occupation,

            sections_json,
            history_json,

            article.views,
            article.color,

        ))


def load_articles():

    with database_connection() as connection:

        rows = connection.execute(
            "SELECT * FROM articles"
        ).fetchall()

    for row in rows:

        history = [

            Revision(**revision)

            for revision in json.loads(
                row["history"]
            )
        ]

        article = Article(

            guild_id=row["guild_id"],
            user_id=row["user_id"],

            name=row["name"],
            avatar_url=row["avatar_url"],
            occupation=row["occupation"],

            sections=json.loads(
                row["sections"]
            ),

            history=history,

            views=row["views"],
            color=row["color"],

        )

        ARTICLES[
            (article.guild_id, article.user_id)
        ] = article

    print(
        f"WikiYou database loaded: "
        f"{len(ARTICLES)} articles"
    )


def get_article(guild_id, user_id):

    return ARTICLES.get(
        (guild_id, user_id)
    )


def server_articles(guild_id):

    return [

        article

        for (server_id, _), article in ARTICLES.items()

        if server_id == guild_id
    ]


def sample_article(member):

    return Article(

        guild_id=member.guild.id,
        user_id=member.id,

        name=member.display_name,

        avatar_url=str(
            member.display_avatar.with_size(256).url
        ),

        occupation="Professional yapper",

        sections={

            "Overview": (
                "A legendary figure in fictional "
                "server history, best known for "
                "appearing exactly when the "
                "conversation gets interesting."
            ),

            "Early life": (
                "Their origins remain undocumented. "
                "Citation needed."
            ),

            "Career": (
                "A distinguished career in "
                "professional yapping."
            ),

            "Historical incidents": (
                "### The Great Yapping Incident\n"
                "A fictional event in server history."
            ),

            "Achievements": (
                "- Professional Yapper Award\n"
                "- Honorary doctorate in nonsense"
            ),

            "Trivia": (
                "- Allegedly knows every inside joke.\n"
                "- Sometimes goes outside."
            ),

            "References": (
                "1. Fictional server archives\n"
                "2. Anonymous historians"
            ),

        },

        preview=True,
    )


def create_article(
    member,
    editor,
    occupation,
    introduction
):

    key = (
        member.guild.id,
        member.id
    )

    if key in ARTICLES:

        return ARTICLES[key], False

    sections = {

        section: ""

        for section in SECTIONS
    }

    sections["Overview"] = (
        introduction.strip()
    )

    article = Article(

        guild_id=member.guild.id,
        user_id=member.id,

        name=member.display_name,

        avatar_url=str(
            member.display_avatar.with_size(256).url
        ),

        occupation=(
            occupation.strip()
            or "Undocumented"
        ),

        sections=sections,

        color=DEFAULT_COLOR,
    )

    article.record(
        editor,
        "Article created",
        after=introduction
    )

    ARTICLES[key] = article

    return article, True


def open_article(member):

    article = get_article(
        member.guild.id,
        member.id
    )

    if article is None:

        return sample_article(member)

    article.name = member.display_name

    article.avatar_url = str(
        member.display_avatar.with_size(256).url
    )

    article.add_view()

    return article


initialize_database()
load_articles()
