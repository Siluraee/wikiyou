from dataclasses import dataclass, field
from datetime import datetime, timezone


SECTIONS = (
    "Overview",
    "Early life",
    "Career",
    "Historical incidents",
    "Achievements",
    "Trivia",
    "References",
)


@dataclass
class Revision:
    editor_id: int
    editor_name: str
    section: str
    timestamp: int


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
    history: list[Revision] = field(default_factory=list)

    def record(self, editor, section):

        self.history.append(
            Revision(
                editor_id=editor.id,
                editor_name=editor.display_name,
                section=section,
                timestamp=int(
                    datetime.now(timezone.utc).timestamp()
                ),
            )
        )

    @property
    def revision(self):
        return len(self.history)

    @property
    def contributors(self):
        return len({
            entry.editor_id
            for entry in self.history
        })


ARTICLES: dict[tuple[int, int], Article] = {}


def get_article(guild_id, user_id):
    return ARTICLES.get((guild_id, user_id))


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
                "A legendary figure in fictional server history, "
                "best known for appearing exactly when the "
                "conversation gets interesting.\n\n"
                "Historians remain perplexed by this "
                "remarkable talent."
            ),

            "Early life": (
                "Their origins are shrouded in mystery. "
                "Citation needed."
            ),

            "Career": (
                "A distinguished career in professional yapping."
            ),

            "Historical incidents": (
                "### The Great Yapping Incident\n"
                "An entirely fictional event in server folklore."
            ),

            "Achievements": (
                "- Honorary doctorate in nonsense\n"
                "- Professional Yapper Award"
            ),

            "Trivia": (
                "- Allegedly knows every inside joke.\n"
                "- Sometimes goes outside."
            ),

            "References": (
                "1. Fictional server archives\n"
                "2. Unofficial historians"
            ),
        },

        preview=True,
    )


def create_article(member, editor, occupation, introduction):

    key = (member.guild.id, member.id)

    if key in ARTICLES:
        return ARTICLES[key], False

    sections = {
        section: ""
        for section in SECTIONS
    }

    sections["Overview"] = introduction.strip()

    article = Article(
        guild_id=member.guild.id,
        user_id=member.id,
        name=member.display_name,
        avatar_url=str(
            member.display_avatar.with_size(256).url
        ),
        occupation=occupation.strip() or "Undocumented",
        sections=sections,
    )

    article.record(editor, "Article created")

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

    article.views += 1

    return article
