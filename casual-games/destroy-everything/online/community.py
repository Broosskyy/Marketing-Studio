"""Support tickets, reports, blocking, guild life, score boards and live events.

Everything players write (guild board, tickets) is length- and rate-limited, can be reported and can be
removed in the dashboard. Google Play asks for exactly that from apps with user content.
"""
import json
import re
import secrets
import store
from common import fail,day_of

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets(
 id INTEGER PRIMARY KEY, player INTEGER NOT NULL REFERENCES players(id), topic TEXT NOT NULL, subject TEXT NOT NULL,
 status TEXT NOT NULL, created INTEGER NOT NULL, updated INTEGER NOT NULL, seen INTEGER NOT NULL DEFAULT 1);
CREATE INDEX IF NOT EXISTS ticket_state ON tickets(status,updated);
CREATE TABLE IF NOT EXISTS ticket_messages(
 id INTEGER PRIMARY KEY, ticket INTEGER NOT NULL REFERENCES tickets(id), at INTEGER NOT NULL,
 author TEXT NOT NULL, admin_name TEXT NOT NULL DEFAULT '', text TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ticket_text ON ticket_messages(ticket,id);
CREATE TABLE IF NOT EXISTS reports(
 id INTEGER PRIMARY KEY, reporter INTEGER NOT NULL REFERENCES players(id), kind TEXT NOT NULL, target INTEGER NOT NULL,
 reason TEXT NOT NULL, text TEXT NOT NULL DEFAULT '', copy TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'open',
 created INTEGER NOT NULL, handled_by TEXT NOT NULL DEFAULT '', UNIQUE(reporter,kind,target));
CREATE TABLE IF NOT EXISTS blocks(
 player INTEGER NOT NULL REFERENCES players(id), blocked INTEGER NOT NULL REFERENCES players(id), PRIMARY KEY(player,blocked));
CREATE TABLE IF NOT EXISTS guild_posts(
 id INTEGER PRIMARY KEY, guild INTEGER NOT NULL, player INTEGER NOT NULL REFERENCES players(id), at INTEGER NOT NULL, text TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS guild_board ON guild_posts(guild,id);
CREATE TABLE IF NOT EXISTS guild_requests(
 player INTEGER PRIMARY KEY REFERENCES players(id), guild INTEGER NOT NULL REFERENCES guilds(id) ON DELETE CASCADE, at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS week_claims(
 kind TEXT NOT NULL, week INTEGER NOT NULL, player INTEGER NOT NULL REFERENCES players(id), tier INTEGER NOT NULL,
 PRIMARY KEY(kind,week,player,tier));
CREATE TABLE IF NOT EXISTS scores(
 board TEXT NOT NULL, period INTEGER NOT NULL, player INTEGER NOT NULL REFERENCES players(id),
 value INTEGER NOT NULL, at INTEGER NOT NULL, PRIMARY KEY(board,period,player));
CREATE INDEX IF NOT EXISTS score_top ON scores(board,period,value DESC);
CREATE TABLE IF NOT EXISTS events(
 id INTEGER PRIMARY KEY, title_de TEXT NOT NULL, title_en TEXT NOT NULL, text_de TEXT NOT NULL DEFAULT '', text_en TEXT NOT NULL DEFAULT '',
 starts INTEGER NOT NULL, ends INTEGER NOT NULL, coin_bonus INTEGER NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1, theme TEXT NOT NULL DEFAULT '');
"""
TOPICS = ("account","purchase","bug","idea","other")
REASONS = ("name","insult","cheating","spam","other")
OPEN_TICKETS = 5
MESSAGES_PER_HOUR = 10
POSTS_PER_HOUR = 20
GUILD_SIZE = 30
# Weekly rewards. Small on purpose: damage is reported by the game, so it must never be worth cheating for.
BOSS_REWARDS = ({"crystals":2},{"crystals":4},{"crystals":6,"coins":2000})
GUILD_GOALS = (60_000,200_000,500_000)
GUILD_REWARDS = ({"coins":1000},{"crystals":3},{"crystals":6})
# board: (period, highest believable value). Reported by the game, so there are no prizes for ranks.
BOARDS = {"endless_day":("day",999),"score_week":("week",5_000_000),"boss_rush_week":("week",100_000),"arena_week":("week",0)}
# Points of the live arena come from the server itself (add_points); the game cannot report them.
SERVER_BOARDS = ("arena_week",)
# The first three arenas of a day give something small, with friends or strangers, won or lost.
ARENA_REWARDS = ({"coins":800},{"coins":1200},{"coins":1500,"crystals":2})

def migrate(db):
    import db as dbx
    db.executescript(dbx.schema(SCHEMA,getattr(db,"postgres",False)))
    dbx.add_column(db,"guilds","about","TEXT NOT NULL DEFAULT ''")
    dbx.add_column(db,"guilds","approval","INTEGER NOT NULL DEFAULT 0")
    dbx.add_column(db,"events","theme","TEXT NOT NULL DEFAULT ''")

def forget(db,pid):
    """Account deletion: everything the player wrote or did here goes too."""
    db.execute("DELETE FROM ticket_messages WHERE ticket IN (SELECT id FROM tickets WHERE player=?)",(pid,))
    for table,column in (("tickets","player"),("reports","reporter"),("guild_posts","player"),("guild_requests","player"),
        ("week_claims","player"),("scores","player"),("gift_claims","player"),("voucher_uses","player"),("blocks","player"),("blocks","blocked")):
        db.execute("DELETE FROM %s WHERE %s=?" % (table,column),(pid,))
    db.execute("DELETE FROM gifts WHERE player=?",(pid,))

def export(db,pid):
    rows=lambda sql: [dict(x) for x in db.execute(sql,(pid,)).fetchall()]
    return {"tickets":rows("SELECT t.id,t.topic,t.subject,t.status,t.created,m.author,m.at,m.text FROM tickets t JOIN ticket_messages m ON m.ticket=t.id WHERE t.player=? ORDER BY m.id"),
        "reports":rows("SELECT kind,target,reason,text,status,created FROM reports WHERE reporter=?"),
        "blocked":rows("SELECT blocked FROM blocks WHERE player=?"),
        "guild_posts":rows("SELECT at,text FROM guild_posts WHERE player=?"),
        "scores":rows("SELECT board,period,value,at FROM scores WHERE player=?"),
        "gifts":rows("SELECT id,title_de,items,coins,crystals,scrap,created FROM gifts WHERE player=?"),
        "vouchers":rows("SELECT code,at FROM voucher_uses WHERE player=?")}

def _text(value,low,high,name="Text"):
    if not isinstance(value,str): fail(400,"%s is missing" % name)
    # one line break at most in a row, no control characters
    value=re.sub(r"\n{3,}","\n\n","".join(c for c in value.strip() if c=="\n" or c.isprintable()))
    if not low<=len(value)<=high: fail(400,"%s: %d-%d characters" % (name,low,high))
    return value

def _id(value,name):
    if type(value) is not int or not 1<=value<=2**53-1: fail(400,"Invalid %s" % name)
    return value

# ---------- support ----------
def ticket_view(db,row,for_admin=False):
    messages=[dict(x) for x in db.execute("SELECT at,author,text"+(",admin_name" if for_admin else "")+" FROM ticket_messages WHERE ticket=? ORDER BY id",(row["id"],))]
    return dict({k:row[k] for k in ("id","topic","subject","status","created","updated")},messages=messages)

def _support(db,method,path,body,pid,now):
    if method=="GET" and path=="/support":
        rows=db.execute("SELECT * FROM tickets WHERE player=? ORDER BY updated DESC LIMIT 20",(pid,)).fetchall()
        result=[dict(ticket_view(db,r),unread=not r["seen"]) for r in rows]
        return {"tickets":result}
    if method!="POST": fail(404,"Unknown support endpoint")
    recent=db.execute("SELECT COUNT(*) FROM ticket_messages m JOIN tickets t ON t.id=m.ticket WHERE t.player=? AND m.author='player' AND m.at>?",(pid,now-3600)).fetchone()[0]
    if path in ("/support/new","/support/reply") and recent>=MESSAGES_PER_HOUR: fail(429,"Too many messages, please wait an hour")
    if path=="/support/new":
        if body.get("topic") not in TOPICS: fail(400,"Unknown topic")
        if db.execute("SELECT COUNT(*) FROM tickets WHERE player=? AND status<>'closed'",(pid,)).fetchone()[0]>=OPEN_TICKETS: fail(409,"Too many open requests")
        subject,text=_text(body.get("subject"),3,80,"Subject").replace("\n"," "),_text(body.get("text"),5,2000)
        tid=db.execute("INSERT INTO tickets(player,topic,subject,status,created,updated) VALUES(?,?,?,'open',?,?)",(pid,body["topic"],subject,now,now)).lastrowid
        db.execute("INSERT INTO ticket_messages(ticket,at,author,text) VALUES(?,?,'player',?)",(tid,now,text))
        return {"ok":True,"ticket":tid}
    row=db.execute("SELECT * FROM tickets WHERE id=? AND player=?",(_id(body.get("id"),"ticket"),pid)).fetchone()
    if not row: fail(404,"Request not found")
    if path=="/support/reply":
        db.execute("INSERT INTO ticket_messages(ticket,at,author,text) VALUES(?,?,'player',?)",(row["id"],now,_text(body.get("text"),2,2000)))
        db.execute("UPDATE tickets SET status='open',updated=? WHERE id=?",(now,row["id"]))
    elif path=="/support/close": db.execute("UPDATE tickets SET status='closed',updated=? WHERE id=?",(now,row["id"]))
    elif path=="/support/seen": db.execute("UPDATE tickets SET seen=1 WHERE id=?",(row["id"],))
    else: fail(404,"Unknown support endpoint")
    return {"ok":True}

# ---------- reports and blocking ----------
def blocked(db,a,b):
    return bool(db.execute("SELECT 1 FROM blocks WHERE (player=? AND blocked=?) OR (player=? AND blocked=?)",(a,b,b,a)).fetchone())

def _safety(db,method,path,body,pid,now):
    if method=="GET" and path=="/blocks":
        return {"blocked":[dict(x) for x in db.execute("SELECT p.id,p.name FROM blocks b JOIN players p ON p.id=b.blocked WHERE b.player=? ORDER BY p.name",(pid,))]}
    if method!="POST": fail(404,"Unknown endpoint")
    if path=="/report":
        kind,target=body.get("kind"),_id(body.get("target"),"target")
        if kind not in ("player","guild","post") or body.get("reason") not in REASONS: fail(400,"Invalid report")
        row=db.execute({"player":"SELECT name FROM players WHERE id=? AND deleted=0","guild":"SELECT name FROM guilds WHERE id=?","post":"SELECT text FROM guild_posts WHERE id=?"}[kind],(target,)).fetchone()
        if not row: fail(404,"Nothing to report there")
        if db.execute("SELECT COUNT(*) FROM reports WHERE reporter=? AND created>?",(pid,now-86400)).fetchone()[0]>=20: fail(429,"Too many reports today")
        text=body.get("text","")
        if text: text=_text(text,1,300)
        db.execute("INSERT OR IGNORE INTO reports(reporter,kind,target,reason,text,copy,created) VALUES(?,?,?,?,?,?,?)",(pid,kind,target,body["reason"],text,row[0],now))
        return {"ok":True}
    target=_id(body.get("player"),"player ID")
    if target==pid: fail(400,"Invalid player ID")
    if path=="/block":
        if not db.execute("SELECT id FROM players WHERE id=?",(target,)).fetchone(): fail(404,"Player not found")
        if db.execute("SELECT COUNT(*) FROM blocks WHERE player=?",(pid,)).fetchone()[0]>=200: fail(409,"Block list full")
        db.execute("INSERT OR IGNORE INTO blocks(player,blocked) VALUES(?,?)",(pid,target))
        lo,hi=sorted((pid,target))
        db.execute("DELETE FROM friends WHERE lo=? AND hi=?",(lo,hi))
        db.execute("DELETE FROM lobby_invites WHERE (player=? AND lobby IN (SELECT id FROM lobbies WHERE owner=?)) OR (player=? AND lobby IN (SELECT id FROM lobbies WHERE owner=?))",(pid,target,target,pid))
    elif path=="/unblock": db.execute("DELETE FROM blocks WHERE player=? AND blocked=?",(pid,target))
    else: fail(404,"Unknown endpoint")
    return {"ok":True}

# ---------- guild life ----------
LINK=re.compile(r"(https?:|www\.|\b[a-z0-9-]+\.(com|net|org|de|gg|io|ru|xyz|link|shop)\b)",re.I)
def guild_damage(db,guild,week):
    return db.execute("SELECT COALESCE(SUM(damage),0) FROM world_boss_hits WHERE guild=? AND week=?",(guild,week)).fetchone()[0]

def _need_guild(game,db,pid,leader=False,officer=False):
    guild=game._member(db,pid)
    if not guild: fail(404,"Not in a guild")
    if leader and guild["role"]!="leader": fail(403,"Leader required")
    if officer and guild["role"]=="member": fail(403,"Guild permission required")
    return guild

def join_guild(db,pid,gid):
    if db.execute("SELECT COUNT(*) FROM members WHERE guild=?",(gid,)).fetchone()[0]>=GUILD_SIZE: fail(409,"Guild full")
    db.execute("INSERT INTO members(player,guild) VALUES(?,?)",(pid,gid))
    db.execute("DELETE FROM guild_requests WHERE player=?",(pid,))

def _guild(game,db,method,path,body,pid,now):
    from server import world_boss_week
    week=world_boss_week(now)
    if method=="GET" and path=="/guild/home":
        guild=game._member(db,pid)
        if not guild:
            asked=db.execute("SELECT g.id,g.name FROM guild_requests r JOIN guilds g ON g.id=r.guild WHERE r.player=?",(pid,)).fetchone()
            return {"guild":None,"asked":dict(asked) if asked else None}
        info=db.execute("SELECT about,approval FROM guilds WHERE id=?",(guild["id"],)).fetchone()
        damage=guild_damage(db,guild["id"],week)
        mine=db.execute("SELECT COUNT(*) FROM world_boss_hits WHERE guild=? AND week=? AND player=?",(guild["id"],week,pid)).fetchone()[0]
        taken={r[0] for r in db.execute("SELECT tier FROM week_claims WHERE kind='guild' AND week=? AND player=?",(week,pid))}
        roster=db.execute("SELECT p.id,p.name,p.look,p.wins,p.last_seen,CASE WHEN g.owner=p.id THEN 'leader' WHEN m.officer=1 THEN 'officer' ELSE 'member' END role,(SELECT COALESCE(SUM(h.damage),0) FROM world_boss_hits h WHERE h.player=p.id AND h.guild=g.id AND h.week=?) damage FROM members m JOIN players p ON p.id=m.player JOIN guilds g ON g.id=m.guild WHERE m.guild=? ORDER BY CASE WHEN g.owner=p.id THEN 0 WHEN m.officer=1 THEN 1 ELSE 2 END,p.name",(week,guild["id"])).fetchall()
        posts=db.execute("SELECT b.id,b.player,p.name,b.at,b.text FROM guild_posts b JOIN players p ON p.id=b.player WHERE b.guild=? AND NOT EXISTS(SELECT 1 FROM blocks x WHERE x.player=? AND x.blocked=b.player) ORDER BY b.id DESC LIMIT 30",(guild["id"],pid)).fetchall()
        requests=db.execute("SELECT p.id,p.name FROM guild_requests r JOIN players p ON p.id=r.player WHERE r.guild=? ORDER BY r.at LIMIT 30",(guild["id"],)).fetchall() if guild["role"]!="member" else []
        return {"guild":dict(guild,about=info["about"],approval=bool(info["approval"]),you=pid),"roster":[dict(r,look=store.look(r["look"]),active_today=day_of(r["last_seen"])==day_of(now),last_seen=0) for r in roster],
            "posts":[dict(x) for x in posts],"requests":[dict(x) for x in requests],
            "week":{"damage":damage,"goals":list(GUILD_GOALS),"rewards":list(GUILD_REWARDS),"took_part":mine>0,"claimed":[i in taken for i in range(3)],"ready":[mine>0 and damage>=g and i not in taken for i,g in enumerate(GUILD_GOALS)]}}
    if method!="POST": return None
    if path=="/guild/find":
        text=body.get("name","")
        if not isinstance(text,str) or len(text)>24 or not re.fullmatch(r"[A-Za-z0-9 _-]*",text): fail(400,"Invalid guild name")
        rows=db.execute("SELECT g.id,g.name,g.about,g.approval,COUNT(m.player) members FROM guilds g JOIN members m ON g.id=m.guild WHERE g.name LIKE ? ESCAPE '\\' GROUP BY g.id,g.name,g.about,g.approval ORDER BY members DESC,g.name LIMIT 30",("%"+text.strip().replace("_","\\_")+"%",)).fetchall()
        return {"guilds":[dict(r,approval=bool(r["approval"]),size=GUILD_SIZE) for r in rows]}
    if path=="/guild/settings":
        guild=_need_guild(game,db,pid,leader=True)
        about=body.get("about","")
        about=_text(about,0,120,"Description").replace("\n"," ") if about else ""
        if LINK.search(about): fail(400,"Links are not allowed here")
        if type(body.get("approval")) is not bool: fail(400,"approval must be true or false")
        db.execute("UPDATE guilds SET about=?,approval=? WHERE id=?",(about,int(body["approval"]),guild["id"]))
        return {"ok":True}
    if path=="/guild/post":
        guild=_need_guild(game,db,pid)
        text=_text(body.get("text"),1,200).replace("\n"," ")
        if LINK.search(text): fail(400,"Links are not allowed here")
        if db.execute("SELECT COUNT(*) FROM guild_posts WHERE player=? AND at>?",(pid,now-3600)).fetchone()[0]>=POSTS_PER_HOUR: fail(429,"Too many messages, please wait an hour")
        db.execute("INSERT INTO guild_posts(guild,player,at,text) VALUES(?,?,?,?)",(guild["id"],pid,now,text))
        db.execute("DELETE FROM guild_posts WHERE guild=? AND id NOT IN (SELECT id FROM guild_posts WHERE guild=? ORDER BY id DESC LIMIT 100)",(guild["id"],guild["id"]))
        return {"ok":True}
    if path=="/guild/post/delete":
        guild=_need_guild(game,db,pid)
        row=db.execute("SELECT player FROM guild_posts WHERE id=? AND guild=?",(_id(body.get("id"),"message"),guild["id"])).fetchone()
        if not row: fail(404,"Message not found")
        if row["player"]!=pid and guild["role"]=="member": fail(403,"Guild permission required")
        db.execute("DELETE FROM guild_posts WHERE id=?",(body["id"],))
        return {"ok":True}
    if path in ("/guild/accept","/guild/decline"):
        guild=_need_guild(game,db,pid,officer=True)
        target=_id(body.get("player"),"player ID")
        if not db.execute("SELECT 1 FROM guild_requests WHERE player=? AND guild=?",(target,guild["id"])).fetchone(): fail(404,"No request from this player")
        if path=="/guild/accept" and not game._member(db,target): join_guild(db,target,guild["id"])
        db.execute("DELETE FROM guild_requests WHERE player=?",(target,))
        return {"ok":True}
    if path=="/guild/week/claim":
        guild=_need_guild(game,db,pid)
        tier=body.get("tier")
        if type(tier) is not int or not 0<=tier<3: fail(400,"Invalid tier")
        if not db.execute("SELECT 1 FROM world_boss_hits WHERE guild=? AND week=? AND player=?",(guild["id"],week,pid)).fetchone(): fail(403,"Fight the world boss for your guild first")
        if guild_damage(db,guild["id"],week)<GUILD_GOALS[tier]: fail(409,"Goal not reached yet")
        return _week_claim(db,"guild",week,pid,tier,GUILD_REWARDS[tier],"Gildenziel %d" % (tier+1),"Guild goal %d" % (tier+1),now)
    return None

def _week_claim(db,kind,week,pid,tier,reward,title_de,title_en,now):
    if db.execute("SELECT 1 FROM week_claims WHERE kind=? AND week=? AND player=? AND tier=?",(kind,week,pid,tier)).fetchone(): fail(409,"Already collected")
    db.execute("INSERT INTO week_claims VALUES(?,?,?,?)",(kind,week,pid,tier))
    return {"ok":True,"gift":store.add_gift(db,pid,title_de,title_en,now,reward,expires=now+30*86400,source=kind+":%d:%d" % (week,tier))}

def boss_claim(db,view,pid,tier,now):
    if type(tier) is not int or not 0<=tier<3: fail(400,"Invalid tier")
    if not view["eligible_tiers"][tier]: fail(409,"Goal not reached yet")
    return _week_claim(db,"boss",view["week"],pid,tier,BOSS_REWARDS[tier],"Weltboss: Stufe %d" % (tier+1),"World boss: tier %d" % (tier+1),now)

# ---------- score boards ----------
def period_of(board,now):
    from server import world_boss_week
    return day_of(now) if BOARDS[board][0]=="day" else world_boss_week(now)

def board_top(db,board,now,limit=50,friends_of=None):
    where,args="",[board,period_of(board,now)]
    if friends_of is not None:
        where=" AND (s.player=? OR EXISTS(SELECT 1 FROM friends f WHERE f.accepted=1 AND ((f.lo=? AND f.hi=s.player) OR (f.hi=? AND f.lo=s.player))))"
        args+=[friends_of]*3
    rows=db.execute("SELECT p.id,p.name,p.look,s.value FROM scores s JOIN players p ON p.id=s.player WHERE s.board=? AND s.period=? AND p.banned=0 AND p.deleted=0"+where+" ORDER BY s.value DESC,s.at,p.id LIMIT ?",args+[limit]).fetchall()
    return [dict(r,look=store.look(r["look"])) for r in rows]

def _scores(db,method,path,body,pid,now,query):
    if method=="POST" and path=="/scores":
        board,value=body.get("board"),body.get("value")
        if board not in BOARDS or board in SERVER_BOARDS: fail(400,"Unknown board")
        if type(value) is not int or not 1<=value<=BOARDS[board][1]: fail(400,"Invalid score")
        period=period_of(board,now)
        db.execute("INSERT INTO scores(board,period,player,value,at) VALUES(?,?,?,?,?) ON CONFLICT(board,period,player) DO UPDATE SET value=excluded.value,at=excluded.at WHERE excluded.value>scores.value",(board,period,pid,value,now))
        best=db.execute("SELECT value FROM scores WHERE board=? AND period=? AND player=?",(board,period,pid)).fetchone()[0]
        rank=1+db.execute("SELECT COUNT(*) FROM scores s JOIN players p ON p.id=s.player WHERE s.board=? AND s.period=? AND s.value>? AND p.banned=0 AND p.deleted=0",(board,period,best)).fetchone()[0]
        return {"board":board,"best":best,"rank":rank}
    if method=="GET" and path=="/scores":
        board=(query.get("board") or [""])[0]
        if board not in BOARDS: fail(400,"Unknown board")
        friends=(query.get("friends") or [""])[0]=="1"
        return {"board":board,"friends":friends,"you":pid,"scores":board_top(db,board,now,50,pid if friends else None)}
    fail(404,"Unknown score endpoint")

def add_points(db,board,pid,points,now):
    db.execute("INSERT INTO scores(board,period,player,value,at) VALUES(?,?,?,?,?) ON CONFLICT(board,period,player) DO UPDATE SET value=scores.value+excluded.value,at=excluded.at",(board,period_of(board,now),pid,points,now))

def arena_done(db,result,now):
    """Points for the week and the daily reward. Strangers only count for points: friends could help each other."""
    day=day_of(now)
    for row in result["players"]:
        if not row["took_part"] or result["seconds"]<15: continue
        if db.execute("SELECT 1 FROM players WHERE id=? AND deleted=0",(row["id"],)).fetchone() is None: continue
        if row["points"]>0: add_points(db,"arena_week",row["id"],row["points"],now)
        done=db.execute("SELECT COUNT(*) FROM week_claims WHERE kind='arena' AND week=? AND player=?",(day,row["id"])).fetchone()[0]
        if done<len(ARENA_REWARDS): _week_claim(db,"arena",day,row["id"],done,ARENA_REWARDS[done],"Live-Arena %d/%d" % (done+1,len(ARENA_REWARDS)),"Live arena %d/%d" % (done+1,len(ARENA_REWARDS)),now)

# ---------- live events ----------
def live_events(db,now):
    """Running and coming events (next 14 days)."""
    rows=db.execute("SELECT id,title_de,title_en,text_de,text_en,starts,ends,coin_bonus,theme FROM events WHERE active=1 AND ends>? AND starts<=? ORDER BY starts LIMIT 10",(now,now+14*86400)).fetchall()
    return [dict(r,running=r["starts"]<=now) for r in rows]

def clean_event(body):
    result={k:_text(body.get(k,""),low,high,k) for k,low,high in (("title_de",3,40),("title_en",3,40),("text_de",0,200),("text_en",0,200))}
    for k in ("starts","ends"):
        if type(body.get(k)) is not int or not 0<body[k]<4_102_444_800: fail(400,"Invalid date")
        result[k]=body[k]
    if not 3600<=result["ends"]-result["starts"]<=31*86400: fail(400,"An event lasts between one hour and 31 days")
    if type(body.get("coin_bonus",0)) is not int or not 0<=body.get("coin_bonus",0)<=100: fail(400,"coin_bonus: whole number from 0 to 100")
    result["coin_bonus"]=body.get("coin_bonus",0)
    result["theme"]=body.get("theme","")
    if result["theme"] not in ("",)+store.THEMES: fail(400,"Unknown theme")
    if type(body.get("active",True)) is not bool: fail(400,"active must be true or false")
    result["active"]=int(body.get("active",True))
    return result

def dispatch(game,db,method,path,body,pid,now,query):
    if path=="/support" or path.startswith("/support/"): return _support(db,method,path,body,pid,now)
    if path in ("/blocks","/block","/unblock","/report"): return _safety(db,method,path,body,pid,now)
    if path=="/scores": return _scores(db,method,path,body,pid,now,query)
    if path=="/inbox" and method=="GET": return {"gifts":store.inbox(db,pid,now)}
    if path.startswith("/guild/"): return _guild(game,db,method,path,body,pid,now)
    return None
