"""Shared command helpers, validation and notification delivery."""
import asyncio
import logging
import difflib
import json
from urllib.parse import urlsplit
import discord
from discord import app_commands, ui
from wiki_data import (WikiError, check_edit, require_article, change, settings, watchers,
                       server_articles, require_mod, audit, configure, get_article)
from wiki_ui import (send_article, safe, PagedText, chunks, wrap_text)

LOG=logging.getLogger("wikiyou")
_background=set()

def background(coro):
    task=asyncio.create_task(coro)
    _background.add(task)
    def done(t):
        _background.discard(t)
        if not t.cancelled() and t.exception():
            LOG.error("WikiYou background task failed: %s",t.exception())
    task.add_done_callback(done)

async def log_event(client,guild_id,message):
    channel_id=settings(guild_id)["log_channel"]
    if not channel_id:
        return
    try:
        channel=client.get_channel(channel_id) or await client.fetch_channel(channel_id)
        if getattr(getattr(channel,"guild",None),"id",None)==guild_id:
            await channel.send(message[:1900],allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException:
        LOG.warning("Unable to send log for server %s",guild_id)

async def notify_change(client,article,editor_id,action,watch=True):
    message=f"WikiYou: **{safe(article.name)}** — {safe(action)} (revision {article.revision})."
    await log_event(client,article.guild_id,message+f" Editor ID: {editor_id}.")
    if not watch: return
    for uid in watchers(article.guild_id,article.user_id):
        if uid==editor_id: continue
        try:
            guild=client.get_guild(article.guild_id)
            if not guild: continue
            # Do not notify users who have left the server.
            member=guild.get_member(uid) or await guild.fetch_member(uid)
            await member.send(f"{safe(guild.name)} — {message}",allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException:
            continue

def editable(interaction,user):
    article=require_article(interaction.guild_id,user.id)
    check_edit(interaction.guild_id,interaction.user.id,user.id,article)
    return article

def own_article(interaction):
    return editable(interaction,interaction.user)

async def changed(interaction,article,action,private=True,page=0):
    background(notify_change(interaction.client,article,interaction.user.id,action))
    await send_article(interaction,article,page,ephemeral=private)

async def modify(interaction,user,action,transform,expected=None):
    article=change(interaction.guild_id,user.id,interaction.user,action,transform,expected)
    await changed(interaction,article,action)
    return article

async def moderate(interaction,user,action,transform):
    require_mod(interaction.user.id)
    article=change(interaction.guild_id,user.id,interaction.user,action,transform,moderation=True)
    audit(interaction.guild_id,interaction.user.id,action,user.id)
    background(notify_change(interaction.client,article,interaction.user.id,action,watch=False))
    await interaction.response.send_message(f"{action}: **{safe(article.name)}**.",ephemeral=True)

def bounded(value,limit,label,allow_empty=False):
    value=value.strip()
    if not value and not allow_empty: raise WikiError(f"{label} cannot be empty.")
    if len(value)>limit: raise WikiError(f"{label} must be at most {limit} characters.")
    return value

def section_key(article,name):
    matches=[key for key in article.sections if key.casefold()==name.strip().casefold()]
    if not matches: raise WikiError("That section does not exist.")
    return matches[0]

async def section_autocomplete(interaction,current):
    target=getattr(interaction.namespace,"user",None)
    uid=getattr(target,"id",None)
    if uid is None: return []
    article=get_article(interaction.guild_id,uid)
    if not article: return []
    return [app_commands.Choice(name=key,value=key) for key in article.sections
            if current.casefold() in key.casefold()][:25]

def valid_url(value):
    value=bounded(value,300,"URL")
    try:
        parsed=urlsplit(value)
    except ValueError: raise WikiError("Enter a valid HTTP or HTTPS URL.")
    if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password:
        raise WikiError("Enter a valid HTTP or HTTPS URL.")
    if any(c.isspace() or c in "<>" for c in value):
        raise WikiError("The URL contains invalid characters.")
    return value

def image_extension(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n"): return "png"
    if raw.startswith(b"\xff\xd8\xff"): return "jpg"
    if raw.startswith((b"GIF87a",b"GIF89a")): return "gif"
    if raw.startswith(b"RIFF") and raw[8:12]==b"WEBP": return "webp"
    raise WikiError("Upload a PNG, JPEG, GIF or WebP image.")

async def list_response(interaction,title,lines,subtitle=None,private=False):
    pages=["\n\n".join(group) for group in chunks(lines,8)] or [""]
    pages=[part for page in pages for part in wrap_text(page,2000)]
    await interaction.response.send_message(view=PagedText(title,pages,subtitle=subtitle),ephemeral=private)

def changes_in_server(guild_id):
    changes=[]
    for article in server_articles(guild_id):
        for number,revision in enumerate(article.history,1):
            changes.append((article,number,revision))
    return sorted(changes,key=lambda row:row[2].get("timestamp",0),reverse=True)

def contributors(guild_id):
    result={}
    for article,_,r in changes_in_server(guild_id):
        uid=r.get("editor_id")
        if uid is None: continue
        item=result.setdefault(uid,{"name":r.get("editor_name","Unknown"),"edits":0,"articles":set()})
        item["edits"]+=1
        item["articles"].add(article.user_id)
    return result

def diff_pages(before,after):
    a=json.dumps(before,ensure_ascii=False,indent=2).splitlines()
    b=json.dumps(after,ensure_ascii=False,indent=2).splitlines()
    diff="\n".join(difflib.unified_diff(a,b,fromfile="Before",tofile="After",lineterm=""))
    if not diff: return ["No changes between these revisions."]
    diff=diff.replace("```","``\u200b`")
    return ["```diff\n"+part+"\n```" for part in wrap_text(diff,1800)]

class WikiModal(ui.Modal):
    """Every modal uses a common error path instead of silently failing."""
    async def on_error(self,interaction,error):
        if isinstance(error,WikiError):
            message=str(error)
        else:
            LOG.error("WikiYou modal failed: %s",error,exc_info=error)
            message="WikiYou could not complete that change. Check the bot logs."
        if interaction.response.is_done():
            await interaction.followup.send(message,ephemeral=True)
        else:
            await interaction.response.send_message(message,ephemeral=True)

def modal_input(modal,label,default="",limit=2000,required=True,long=False,placeholder=None):
    field=ui.TextInput(default=default or None,max_length=limit,required=required,
                       style=discord.TextStyle.paragraph if long else discord.TextStyle.short,
                       placeholder=placeholder)
    modal.add_item(ui.Label(text=label,component=field))
    return field

def featured_article(guild_id):
    from datetime import datetime,timezone
    import hashlib
    articles=sorted(server_articles(guild_id),key=lambda a:a.user_id)
    if not articles: return None
    day=datetime.now(timezone.utc).date().isoformat()
    config=settings(guild_id)
    if config["featured_day"]==day:
        existing=get_article(guild_id,config["featured_id"])
        if existing: return existing
    index=int.from_bytes(hashlib.sha256(f"{guild_id}:{day}".encode()).digest()[:8],"big")%len(articles)
    selected=articles[index]
    configure(guild_id,featured_day=day,featured_id=selected.user_id)
    return selected
