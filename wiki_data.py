"""Persistent per-server article database; compatible with the previous Lite schema."""
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_COLOR = 0xB8A9CE
SECTIONS = ("Overview", "Early life", "Career", "Historical incidents", "Achievements", "Trivia", "References")
DATABASE = Path(os.getenv("WIKI_DATABASE_PATH", str(Path(__file__).resolve().with_name("wikiyou.db"))))
MODERATOR_IDS = {1363223817379385657, 925507852175568928, 1135972434323980388, 854627835041939466}

class WikiError(Exception):
    pass

@contextmanager
def db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE, timeout=15)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def encode(obj):
    return json.dumps(obj, ensure_ascii=False)

def now():
    return int(time.time())

def initialize():
    with db() as conn:
        existed = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='articles'").fetchone() is not None
        conn.execute("""CREATE TABLE IF NOT EXISTS articles (
            guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL, name TEXT NOT NULL,
            avatar_url TEXT NOT NULL, occupation TEXT NOT NULL, sections TEXT NOT NULL,
            history TEXT NOT NULL, views INTEGER NOT NULL DEFAULT 0,
            color INTEGER NOT NULL DEFAULT 12102094, PRIMARY KEY(guild_id,user_id))""")
        columns = {r["name"] for r in conn.execute("PRAGMA table_info(articles)")}
        if existed and "extras" not in columns:
            backup = DATABASE.with_name(DATABASE.name + ".pre-full-upgrade.bak")
            if not backup.exists():
                destination = sqlite3.connect(backup)
                try:
                    conn.backup(destination)
                finally:
                    destination.close()
        for name, sql in {
            "extras": "TEXT NOT NULL DEFAULT '{}'",
            "protected": "INTEGER NOT NULL DEFAULT 0",
            "deleted": "INTEGER NOT NULL DEFAULT 0",
            "reverts": "INTEGER NOT NULL DEFAULT 0",
            "thread_id": "INTEGER",
            "created_at": "INTEGER NOT NULL DEFAULT 0",
        }.items():
            if name not in columns:
                conn.execute(f"ALTER TABLE articles ADD COLUMN {name} {sql}")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS restrictions (
                guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
                PRIMARY KEY(guild_id,user_id));
            CREATE TABLE IF NOT EXISTS watchers (
                guild_id INTEGER NOT NULL, article_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL, PRIMARY KEY(guild_id,article_id,user_id));
            CREATE TABLE IF NOT EXISTS settings (
                guild_id INTEGER PRIMARY KEY, log_channel INTEGER,
                edit_mode TEXT NOT NULL DEFAULT 'everyone',
                featured_day TEXT, featured_id INTEGER);
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL, reporter_id INTEGER NOT NULL,
                reason TEXT NOT NULL, created_at INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL, extension TEXT NOT NULL, data BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS moderation_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
                actor_id INTEGER NOT NULL, action TEXT NOT NULL, target_id INTEGER,
                at INTEGER NOT NULL);
        """)

@dataclass
class Article:
    guild_id: int
    user_id: int
    name: str
    avatar_url: str
    occupation: str
    sections: dict
    history: list = field(default_factory=list)
    views: int = 0
    color: int = DEFAULT_COLOR
    extras: dict = field(default_factory=dict)
    protected: bool = False
    deleted: bool = False
    reverts: int = 0
    thread_id: int | None = None
    created_at: int = field(default_factory=now)

    @property
    def revision(self):
        return len(self.history)
    @property
    def contributors(self):
        return len({r["editor_id"] for r in self.history if r.get("editor_id") is not None})
    def snapshot(self):
        return deepcopy({"occupation": self.occupation, "sections": self.sections,
                         "color": self.color, "extras": self.extras})
    def apply(self, snapshot):
        self.occupation = snapshot.get("occupation", "")
        self.sections = deepcopy(snapshot.get("sections", {}))
        self.color = snapshot.get("color", DEFAULT_COLOR)
        self.extras = deepcopy(snapshot.get("extras", {}))

def article_from_row(row):
    article = Article(
        guild_id=row["guild_id"], user_id=row["user_id"], name=row["name"],
        avatar_url=row["avatar_url"], occupation=row["occupation"],
        sections=json.loads(row["sections"]), history=json.loads(row["history"]),
        views=row["views"], color=row["color"], extras=json.loads(row["extras"]),
        protected=bool(row["protected"]), deleted=bool(row["deleted"]),
        reverts=row["reverts"], thread_id=row["thread_id"], created_at=row["created_at"],
    )
    # Recover old snapshots only where the earlier version stored sufficient undo data.
    # Never invent historical content if an old edit did not record it.
    snap = article.snapshot()
    for index in range(len(article.history) - 1, -1, -1):
        revision = article.history[index]
        if revision.get("snapshot") is not None:
            snap = deepcopy(revision["snapshot"])
        elif snap is not None:
            revision["snapshot"] = deepcopy(snap)
        if snap is None or index == 0:
            continue
        if "snapshot" in article.history[index-1] and article.history[index-1]["snapshot"] is not None:
            snap = deepcopy(article.history[index-1]["snapshot"])
            continue
        action = revision.get("section")
        before = revision.get("before")
        if action in snap["sections"] and isinstance(before, str):
            snap["sections"][action] = before
        elif action == "Article color updated" and isinstance(before, str):
            try:
                snap["color"] = int(before.lstrip("#"), 16)
            except ValueError:
                snap = None
        else:
            snap = None
    if not article.created_at and article.history:
        article.created_at = article.history[0].get("timestamp", 0)
    return article

def _save(conn, article):
    conn.execute("""INSERT INTO articles
        (guild_id,user_id,name,avatar_url,occupation,sections,history,views,color,extras,
         protected,deleted,reverts,thread_id,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(guild_id,user_id) DO UPDATE SET
        name=excluded.name, avatar_url=excluded.avatar_url, occupation=excluded.occupation,
        sections=excluded.sections, history=excluded.history, views=excluded.views,
        color=excluded.color, extras=excluded.extras, protected=excluded.protected,
        deleted=excluded.deleted, reverts=excluded.reverts, thread_id=excluded.thread_id,
        created_at=excluded.created_at""", (
        article.guild_id, article.user_id, article.name, article.avatar_url, article.occupation,
        encode(article.sections), encode(article.history), article.views, article.color,
        encode(article.extras), int(article.protected), int(article.deleted),
        article.reverts, article.thread_id, article.created_at))

def get_article(guild_id, user_id, deleted=False):
    with db() as conn:
        row = conn.execute("SELECT * FROM articles WHERE guild_id=? AND user_id=?",
                           (guild_id, user_id)).fetchone()
    if row is None or (row["deleted"] and not deleted):
        return None
    return article_from_row(row)

def require_article(guild_id, user_id, deleted=False):
    article = get_article(guild_id, user_id, deleted)
    if article is None:
        raise WikiError("This member does not have a wiki article yet.")
    return article

def server_articles(guild_id, deleted=False):
    with db() as conn:
        rows = conn.execute("SELECT * FROM articles WHERE guild_id=?" +
                            ("" if deleted else " AND deleted=0"), (guild_id,)).fetchall()
    return [article_from_row(row) for row in rows]

def is_mod(user_id):
    return user_id in MODERATOR_IDS

def require_mod(user_id):
    if not is_mod(user_id):
        raise WikiError("You are not authorized to use WikiYou moderation commands.")

def settings(guild_id):
    with db() as conn:
        row = conn.execute("SELECT * FROM settings WHERE guild_id=?", (guild_id,)).fetchone()
    return dict(row) if row else {"guild_id": guild_id, "log_channel": None,
                                  "edit_mode": "everyone", "featured_day": None, "featured_id": None}

def configure(guild_id, **updates):
    data = settings(guild_id)
    data.update(updates)
    with db() as conn:
        conn.execute("""INSERT INTO settings (guild_id,log_channel,edit_mode,featured_day,featured_id)
            VALUES (?,?,?,?,?) ON CONFLICT(guild_id) DO UPDATE SET
            log_channel=excluded.log_channel,edit_mode=excluded.edit_mode,
            featured_day=excluded.featured_day,featured_id=excluded.featured_id""",
            (guild_id,data["log_channel"],data["edit_mode"],data["featured_day"],data["featured_id"]))
    return data

def restricted(guild_id, user_id):
    with db() as conn:
        return conn.execute("SELECT 1 FROM restrictions WHERE guild_id=? AND user_id=?",
                            (guild_id,user_id)).fetchone() is not None

def set_restriction(guild_id, user_id, value):
    with db() as conn:
        if value:
            conn.execute("INSERT OR IGNORE INTO restrictions VALUES (?,?)", (guild_id,user_id))
        else:
            conn.execute("DELETE FROM restrictions WHERE guild_id=? AND user_id=?", (guild_id,user_id))

def check_edit(guild_id, editor_id, owner_id, article=None):
    if restricted(guild_id, editor_id):
        raise WikiError("Your WikiYou editing privileges are restricted.")
    if article and article.deleted:
        raise WikiError("This article is deleted.")
    if is_mod(editor_id):
        return
    if article and article.protected:
        raise WikiError("This article is protected by WikiYou moderation.")
    mode = settings(guild_id)["edit_mode"]
    if mode == "moderators" or (mode == "owners" and editor_id != owner_id):
        raise WikiError("This server's WikiYou editing permissions do not allow this change.")

def append_revision(article, editor, action):
    article.history.append({"editor_id": editor.id, "editor_name": editor.display_name,
        "section": action, "timestamp": now(), "snapshot": article.snapshot()})

def create_article(member, editor, occupation, introduction):
    gid = member.guild.id
    check_edit(gid, editor.id, member.id)
    with db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM articles WHERE guild_id=? AND user_id=?",
                           (gid,member.id)).fetchone()
        if row:
            article = article_from_row(row)
            if article.deleted:
                raise WikiError("This article was deleted. A WikiYou moderator can restore it.")
            return article, False
        article = Article(gid, member.id, member.display_name, str(member.display_avatar.with_size(256).url),
                          occupation.strip(), {name: "" for name in SECTIONS})
        article.sections["Overview"] = introduction.strip()
        append_revision(article, editor, "Article created")
        _save(conn,article)
    return article, True

def open_by_id(guild_id, user_id, member=None):
    with db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM articles WHERE guild_id=? AND user_id=? AND deleted=0",
                           (guild_id,user_id)).fetchone()
        if row is None:
            raise WikiError("This member does not have a wiki article yet.")
        article = article_from_row(row)
        article.views += 1
        if member is not None:
            article.name = member.display_name
            article.avatar_url = str(member.display_avatar.with_size(256).url)
        _save(conn,article)
    return article

def open_article(member):
    return open_by_id(member.guild.id,member.id,member)

def change(guild_id, user_id, editor, action, transform, expected=None, moderation=False):
    # Permission checks and revision validation apply equally to commands and modal submissions.
    if moderation:
        require_mod(editor.id)
    with db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM articles WHERE guild_id=? AND user_id=?",
                           (guild_id,user_id)).fetchone()
        if row is None:
            raise WikiError("This member does not have a wiki article yet.")
        article = article_from_row(row)
        if not moderation:
            check_edit(guild_id,editor.id,user_id,article)
        if expected is not None and expected != article.revision:
            raise WikiError("The article changed while you were editing. Reopen it and try again.")
        transform(article)
        append_revision(article,editor,action)
        _save(conn,article)
    return article

def set_color(guild_id, editor, color):
    return change(guild_id,editor.id,editor,"Article color updated",
                  lambda article: setattr(article,"color",color))

def get_snapshot(article, revision):
    if not 1 <= revision <= article.revision:
        raise WikiError(f"Choose a revision from 1 to {article.revision}.")
    snapshot = article.history[revision-1].get("snapshot")
    if snapshot is None:
        raise WikiError("This older revision was recorded before full snapshots were available.")
    return deepcopy(snapshot)

def historical_article(article, revision):
    result = deepcopy(article)
    result.apply(get_snapshot(article,revision))
    result.history = result.history[:revision]
    return result

def set_thread(guild_id, user_id, thread_id):
    with db() as conn:
        conn.execute("UPDATE articles SET thread_id=? WHERE guild_id=? AND user_id=? AND deleted=0",
                     (thread_id,guild_id,user_id))

def set_watch(guild_id, article_id, user_id, enabled):
    with db() as conn:
        if enabled:
            conn.execute("INSERT OR IGNORE INTO watchers VALUES (?,?,?)", (guild_id,article_id,user_id))
        else:
            conn.execute("DELETE FROM watchers WHERE guild_id=? AND article_id=? AND user_id=?",
                         (guild_id,article_id,user_id))

def watchers(guild_id, article_id):
    with db() as conn:
        return [row[0] for row in conn.execute(
            "SELECT user_id FROM watchers WHERE guild_id=? AND article_id=?", (guild_id,article_id))]

def report(guild_id, article_id, reporter_id, reason):
    require_article(guild_id,article_id)
    with db() as conn:
        cursor = conn.execute("INSERT INTO reports(guild_id,article_id,reporter_id,reason,created_at) VALUES(?,?,?,?,?)",
                              (guild_id,article_id,reporter_id,reason,now()))
        return cursor.lastrowid

def recent_reports(guild_id):
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM reports WHERE guild_id=? ORDER BY id DESC LIMIT 5",
                                               (guild_id,))]

def audit(guild_id, actor_id, action, target_id=None):
    with db() as conn:
        conn.execute("INSERT INTO moderation_log(guild_id,actor_id,action,target_id,at) VALUES(?,?,?,?,?)",
                     (guild_id,actor_id,action,target_id,now()))

def add_image(guild_id, user_id, editor, extension, data, caption):
    with db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM articles WHERE guild_id=? AND user_id=?",
                           (guild_id,user_id)).fetchone()
        if not row:
            raise WikiError("This member does not have a wiki article yet.")
        article = article_from_row(row)
        check_edit(guild_id,editor.id,user_id,article)
        images = article.extras.setdefault("images",[])
        if len(images) >= 20:
            raise WikiError("An article can contain up to 20 images.")
        cursor = conn.execute("INSERT INTO media(guild_id,article_id,extension,data) VALUES(?,?,?,?)",
                              (guild_id,user_id,extension,data))
        images.append({"id":cursor.lastrowid,"caption":caption})
        append_revision(article,editor,"Image added")
        _save(conn,article)
    return article

def image_bytes(guild_id, article_id, image_id):
    with db() as conn:
        row = conn.execute("SELECT extension,data FROM media WHERE guild_id=? AND article_id=? AND id=?",
                           (guild_id,article_id,image_id)).fetchone()
    return (row["extension"],row["data"]) if row else None

initialize()
