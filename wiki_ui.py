"""Native Discord Components V2 layouts. No fictional sample articles."""
import io
import discord
from discord import ui
from wiki_data import DEFAULT_COLOR, WikiError, get_article, image_bytes, open_by_id

def safe(value):
    return discord.utils.escape_markdown(discord.utils.escape_mentions(" ".join(str(value).split())))

def text(content):
    return ui.TextDisplay(content)

def panel(*children, color=DEFAULT_COLOR):
    return ui.Container(*children, accent_colour=discord.Color(color))

def divider():
    return ui.Separator(spacing=discord.SeparatorSpacing.small)

def chunks(items, size):
    return [items[i:i+size] for i in range(0,len(items),size)]

def wrap_text(value, limit=2200):
    return [value[i:i+limit] for i in range(0,len(value),limit)] or [""]

class PagedText(ui.LayoutView):
    def __init__(self, title, pages, page=0, color=DEFAULT_COLOR, subtitle=None):
        super().__init__(timeout=900)
        self.title, self.pages, self.page, self.color, self.subtitle = title, pages or [""], page,color,subtitle
        previous = ui.Button(label="◀", disabled=page==0)
        following = ui.Button(label="▶", disabled=page==len(self.pages)-1)
        async def navigate(interaction, next_page):
            await interaction.response.edit_message(view=PagedText(title,self.pages,next_page,color,subtitle))
            self.stop()
        async def prev(interaction): await navigate(interaction,page-1)
        async def nxt(interaction): await navigate(interaction,page+1)
        previous.callback, following.callback = prev,nxt
        header = f"# {title}" + (f"\n-# {subtitle}" if subtitle else "")
        items = [text(header), divider()]
        if self.pages[page]:
            items.append(text(self.pages[page]))
        items.extend([divider(), text(f"-# Page {page+1} of {len(self.pages)}"),ui.ActionRow(previous,following)])
        self.add_item(panel(*items,color=color))

def history_view(article):
    lines = [f"**#{index} · {safe(r.get('section','Revision'))}**\n"
             f"-# {safe(r.get('editor_name','Unknown'))} · <t:{r.get('timestamp',0)}:R>"
             for index,r in reversed(list(enumerate(article.history,1)))]
    return PagedText("Revision history", ["\n\n".join(group) for group in chunks(lines,7)],
                     color=article.color,subtitle=safe(article.name))

def article_pages(article):
    pages = [(name, "text", body) for name,body in article.sections.items()]
    for index,image in enumerate(article.extras.get("images",[]),1):
        pages.append((f"Gallery · {index}","image",image))
    # References and related material are actual user contributions, not placeholders.
    references = article.extras.get("references",[])
    for group in chunks(references,5):
        pages.append(("Citations","text","\n\n".join(
            f"**{safe(ref.get('label') or 'Reference')}**\n<{ref['url']}>" for ref in group)))
    links = article.extras.get("links",[])
    for group in chunks(links,15):
        pages.append(("Related articles","links",group))
    return pages or [("Overview","text","")]

class ArticleView(ui.LayoutView):
    def __init__(self, article, page=0, historical=False):
        super().__init__(timeout=900)
        self.article, self.historical = article,historical
        self.pages = article_pages(article)
        self.page = min(max(page,0),len(self.pages)-1)
        self.files = []
        self.build()

    def build(self):
        article = self.article
        page = self.page
        heading,kind,content = self.pages[page]
        name = safe(article.name)
        status = "Historical revision" if self.historical else "Community article"
        header = [f"# {name}", "-# People / Server members"]
        if article.occupation: header.append(f"**Occupation:** {safe(article.occupation)}")
        for key,value in article.extras.get("infobox",{}).items():
            if value: header.append(f"**{safe(key)}:** {safe(value)}")
        categories = article.extras.get("categories",[])
        if categories: header.append("**Categories:** " + ", ".join(safe(c) for c in categories)[:250])
        if article.protected: header.append("-# Protected article")
        start = (page//25)*25
        menu = ui.Select(placeholder="Contents — select a section", options=[
            discord.SelectOption(label=name[:100],value=str(index),default=index==page)
            for index,(name,_,_) in enumerate(self.pages[start:start+25],start)
        ])
        async def choose(interaction):
            await self.navigate(interaction,int(menu.values[0]))
        menu.callback = choose
        body = [text(f"## {safe(heading)}")]
        if kind=="text" and content:
            body.append(text(content))
        elif kind=="image":
            stored = image_bytes(article.guild_id,article.user_id,content["id"])
            if stored:
                extension,data = stored
                filename = f"wiki-{content['id']}.{extension}"
                self.files.append(discord.File(io.BytesIO(data),filename=filename))
                body.append(ui.MediaGallery(discord.MediaGalleryItem(f"attachment://{filename}",
                    description=content.get("caption","")[:256] or None)))
            if content.get("caption"):
                body.append(text(content["caption"]))
        elif kind=="links":
            linked = [(uid,get_article(article.guild_id,uid)) for uid in content]
            linked = [(uid,item) for uid,item in linked if item]
            if linked:
                selector = ui.Select(placeholder="Open a related article",options=[
                    discord.SelectOption(label=item.name[:100],value=str(uid)) for uid,item in linked])
                async def follow(interaction):
                    try:
                        target = open_by_id(article.guild_id,int(selector.values[0]))
                        await replace_article(interaction,target)
                        self.stop()
                    except WikiError as error:
                        await interaction.response.send_message(str(error),ephemeral=True)
                selector.callback=follow
                body.append(ui.ActionRow(selector))
        previous=ui.Button(label="◀",disabled=page==0)
        following=ui.Button(label="▶",disabled=page==len(self.pages)-1)
        history=ui.Button(label="History")
        home=ui.Button(label="Home",emoji="🏠")
        async def prev(interaction): await self.navigate(interaction,page-1)
        async def nxt(interaction): await self.navigate(interaction,page+1)
        async def hist(interaction):
            current=get_article(article.guild_id,article.user_id)
            if current is None:
                return await interaction.response.send_message("This article no longer exists.",ephemeral=True)
            await interaction.response.send_message(view=history_view(current),ephemeral=True)
        async def go_home(interaction):
            from commands.home import HomeView
            await interaction.response.edit_message(view=HomeView(interaction.guild),attachments=[])
            self.stop()
        previous.callback,following.callback,history.callback,home.callback=prev,nxt,hist,go_home
        self.add_item(panel(
            text("# WikiYou\n-# The unofficial encyclopedia of your server"),
            divider(),
            ui.Section(text("\n".join(header)),accessory=ui.Thumbnail(article.avatar_url)),
            divider(),text("## Contents"),ui.ActionRow(menu),divider(),*body,divider(),
            text(f"-# {status} • Revision {article.revision} • {article.contributors} contributors • {article.views} views\n"
                 f"-# Section {page+1} of {len(self.pages)} • Fictional server lore"),
            ui.ActionRow(previous,following,history,home),color=article.color))

    async def navigate(self,interaction,page):
        if not get_article(self.article.guild_id,self.article.user_id):
            await interaction.response.send_message("This article no longer exists.",ephemeral=True)
            return
        article=self.article if self.historical else get_article(self.article.guild_id,self.article.user_id)
        if not article:
            await interaction.response.send_message("This article no longer exists.",ephemeral=True)
            return
        await replace_article(interaction,article,page,self.historical)
        self.stop()

async def send_article(interaction,article,page=0,ephemeral=False,historical=False):
    view=ArticleView(article,page,historical)
    kwargs={"view":view,"ephemeral":ephemeral}
    if view.files: kwargs["files"]=view.files
    if interaction.response.is_done():
        await interaction.followup.send(**kwargs)
    else:
        await interaction.response.send_message(**kwargs)

async def replace_article(interaction,article,page=0,historical=False):
    view=ArticleView(article,page,historical)
    await interaction.response.edit_message(view=view,attachments=view.files)

class ArticleDirectory(ui.LayoutView):
    def __init__(self,title,articles,page=0,details=None):
        super().__init__(timeout=900)
        self.title,self.articles,self.page,self.details=title,articles,page,details
        total=max(1,(len(articles)+11)//12)
        entries=articles[page*12:(page+1)*12]
        lines=[f"**{safe(a.name)}** — {details(a) if details else f'{a.views} views · {a.revision} revisions'}"
               for a in entries]
        items=[text(f"# {title}\n-# {len(articles)} articles"),divider()]
        if lines:
            items.append(text("\n".join(lines)))
            menu=ui.Select(placeholder="Open an article",options=[
                discord.SelectOption(label=a.name[:100],value=str(a.user_id),
                                     description=f"{a.views} views · {a.revision} revisions") for a in entries])
            async def open_selected(interaction):
                try:
                    article=open_by_id(interaction.guild_id,int(menu.values[0]))
                    await replace_article(interaction,article)
                    self.stop()
                except WikiError as error:
                    await interaction.response.send_message(str(error),ephemeral=True)
            menu.callback=open_selected
            items.append(ui.ActionRow(menu))
        else:
            items.append(text("No matching articles."))
        prev=ui.Button(label="◀",disabled=page==0)
        nxt=ui.Button(label="▶",disabled=page>=total-1)
        async def navigate(interaction,p):
            await interaction.response.edit_message(view=ArticleDirectory(title,articles,p,details))
            self.stop()
        async def previous(interaction): await navigate(interaction,page-1)
        async def following(interaction): await navigate(interaction,page+1)
        prev.callback,nxt.callback=previous,following
        items.extend([divider(),text(f"-# Page {page+1} of {total}"),ui.ActionRow(prev,nxt)])
        self.add_item(panel(*items))
