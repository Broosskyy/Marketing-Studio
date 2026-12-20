"""Destroy Everything independent online prototype. Python 3.11+, SQLite, no dependencies."""
import argparse
import contextlib
import sys
sys.modules.setdefault("server",sys.modules[__name__])
import hashlib
import json
import os
import re
import secrets
import sqlite3
import time
import threading
from arena import ArenaHub,ArenaError
from common import APIError,fail,password_hash,password_ok,token_hash,day_of
import services
import admin_api
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS players(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
 password TEXT NOT NULL, wins INTEGER NOT NULL DEFAULT 0, losses INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS sessions(
 token TEXT PRIMARY KEY, player INTEGER NOT NULL REFERENCES players(id),
 expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS guilds(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
 owner INTEGER NOT NULL REFERENCES players(id));
CREATE TABLE IF NOT EXISTS members(
 player INTEGER PRIMARY KEY REFERENCES players(id), guild INTEGER NOT NULL REFERENCES guilds(id));
CREATE TABLE IF NOT EXISTS matches(
 id INTEGER PRIMARY KEY, a INTEGER NOT NULL REFERENCES players(id),
 b INTEGER REFERENCES players(id), status TEXT NOT NULL DEFAULT 'waiting',
 turn INTEGER NOT NULL DEFAULT 0, next INTEGER, hp_a INTEGER NOT NULL DEFAULT 100,
 hp_b INTEGER NOT NULL DEFAULT 100, guard_a INTEGER NOT NULL DEFAULT 0,
 guard_b INTEGER NOT NULL DEFAULT 0, charge_a INTEGER NOT NULL DEFAULT 0,
 charge_b INTEGER NOT NULL DEFAULT 0, deadline INTEGER NOT NULL,
 winner INTEGER REFERENCES players(id), last TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS match_queue ON matches(status,id);
CREATE TABLE IF NOT EXISTS season_stats(
 season TEXT NOT NULL, player INTEGER NOT NULL REFERENCES players(id),
 rating INTEGER NOT NULL DEFAULT 1000, wins INTEGER NOT NULL DEFAULT 0,
 losses INTEGER NOT NULL DEFAULT 0, draws INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(season,player));
CREATE INDEX IF NOT EXISTS season_ranking ON season_stats(season,rating DESC);
CREATE TABLE IF NOT EXISTS friends(
 lo INTEGER NOT NULL REFERENCES players(id), hi INTEGER NOT NULL REFERENCES players(id),
 sender INTEGER NOT NULL REFERENCES players(id), accepted INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(lo,hi), CHECK(lo<hi), CHECK(sender=lo OR sender=hi));
CREATE TABLE IF NOT EXISTS lobbies(
 id INTEGER PRIMARY KEY, owner INTEGER NOT NULL REFERENCES players(id), expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS lobby_members(
 player INTEGER PRIMARY KEY REFERENCES players(id), lobby INTEGER NOT NULL REFERENCES lobbies(id) ON DELETE CASCADE,
 ready INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS lobby_roster ON lobby_members(lobby);
CREATE TABLE IF NOT EXISTS lobby_invites(
 lobby INTEGER NOT NULL REFERENCES lobbies(id) ON DELETE CASCADE,
 player INTEGER NOT NULL REFERENCES players(id), expires INTEGER NOT NULL, PRIMARY KEY(lobby,player));
CREATE INDEX IF NOT EXISTS lobby_invitee ON lobby_invites(player);
CREATE TABLE IF NOT EXISTS world_boss_hits(
 id INTEGER PRIMARY KEY, week INTEGER NOT NULL, day INTEGER NOT NULL,
 player INTEGER NOT NULL REFERENCES players(id), guild INTEGER, damage INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS world_boss_week ON world_boss_hits(week,player);
"""
# World boss: one shared health pool per week for all players. Clients report the boss damage of
# their weekly boss run; the server caps each report at one full local boss (no client can submit
# more than a real run could deal) and allows WORLD_BOSS_DAILY_HITS reports per UTC day.
WORLD_BOSS_HP=int(os.environ.get("DESTROY_WORLD_BOSS_HP","5000000"))
WORLD_BOSS_HIT_CAP=50000
WORLD_BOSS_DAILY_HITS=3
WORLD_BOSS_TIERS=(25,50,100)
def world_boss_week(now): return int((now//86400+3)//7)
def public_player(row):
    return {"id":row["id"],"name":row["name"],"wins":row["wins"],"losses":row["losses"],"points":row["wins"]*3}
def season_id(now):
    return time.strftime("%Y-%m",time.gmtime(now))
def league(rating):
    return next(name for threshold,name in [(2400,"Legend"),(2100,"Champion"),(1800,"Master"),(1550,"Diamond"),(1350,"Platinum"),(1150,"Gold"),(1000,"Silver"),(0,"Bronze")] if rating>=threshold)
class Game:
    def __init__(self,path,test_payments=False):
        self.path=path
        self.test_payments=bool(test_payments)
        self.arena=ArenaHub()
        with self.connect() as db:
            db.executescript(SCHEMA)
            services.migrate(db)
            admin_api.migrate(db)
            if 'season' not in {r[1] for r in db.execute('PRAGMA table_info(matches)')}:
                db.execute("ALTER TABLE matches ADD COLUMN season TEXT")
            if 'private' not in {r[1] for r in db.execute('PRAGMA table_info(matches)')}:
                db.execute('ALTER TABLE matches ADD COLUMN private INTEGER NOT NULL DEFAULT 0')
            if 'officer' not in {r[1] for r in db.execute('PRAGMA table_info(members)')}:
                db.execute('ALTER TABLE members ADD COLUMN officer INTEGER NOT NULL DEFAULT 0')
    @contextlib.contextmanager
    def connect(self):
        # Commit on success, roll back on error, and always close the connection.
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db: yield db
        finally:
            db.close()
    def _session(self,db,pid,now):
        token=secrets.token_urlsafe(32)
        db.execute("DELETE FROM sessions WHERE expires<=?",(now,))
        db.execute("INSERT INTO sessions VALUES(?,?,?)",(token_hash(token),pid,now+86400))
        return {"token":token,"expires":now+86400}
    def _identity(self,db,token,now):
        row=db.execute("SELECT player FROM sessions WHERE token=? AND expires>?",(token_hash(token),now)).fetchone()
        if not row: fail(401,"Sign in required")
        services.touch(db,row["player"],now)
        return row["player"]
    def _match(self,db,pid):
        return db.execute("SELECT * FROM matches WHERE (a=? OR b=?) AND status IN ('waiting','active') ORDER BY id DESC LIMIT 1",(pid,pid)).fetchone()
    def _latest(self,db,pid):
        return self._match(db,pid) or db.execute("SELECT * FROM matches WHERE a=? OR b=? ORDER BY id DESC LIMIT 1",(pid,pid)).fetchone()
    def _match_view(self,db,row,pid):
        if not row: return {"match":None}
        result={key:row[key] for key in ("id","status","turn","next","hp_a","hp_b","charge_a","charge_b","guard_a","guard_b","deadline","winner","last")}
        result["season"]=row["season"]
        result["private"]=bool(row["private"])
        result["a"]=row["a"]
        result["b"]=row["b"]
        result["you"]=pid
        result["name_a"]=db.execute("SELECT name FROM players WHERE id=?",(row["a"],)).fetchone()[0]
        result["name_b"]=db.execute("SELECT name FROM players WHERE id=?",(row["b"],)).fetchone()[0] if row["b"] else ""
        return {"match":result}
    def _rank(self,db,pid,season):
        row=db.execute("SELECT rating,wins,losses,draws FROM season_stats WHERE season=? AND player=?",(season,pid)).fetchone()
        result=dict(row) if row else {"rating":1000,"wins":0,"losses":0,"draws":0}
        result["league"]=league(result["rating"])
        return result
    def _finish(self,db,row,winner,reason):
        if row["status"]!="active": fail(409,"Match already ended")
        db.execute("UPDATE matches SET status='done',winner=?,next=NULL,last=? WHERE id=?",(winner,reason,row["id"]))
        if row["private"]: return
        if winner is not None:
            loser=row["b"] if winner==row["a"] else row["a"]
            db.execute("UPDATE players SET wins=wins+1 WHERE id=?",(winner,))
            db.execute("UPDATE players SET losses=losses+1 WHERE id=?",(loser,))
        if row["season"]:
            season=row["season"]
            ra=self._rank(db,row["a"],season)["rating"]
            rb=self._rank(db,row["b"],season)["rating"]
            score=0.5 if winner is None else float(winner==row["a"])
            expected=1/(1+10**max(-8,min(8,(rb-ra)/400)))
            delta=round(32*(score-expected))
            for pid,rating in ((row["a"],max(0,ra+delta)),(row["b"],max(0,rb-delta))):
                db.execute("INSERT INTO season_stats(season,player,rating,wins,losses,draws) VALUES(?,?,?,?,?,?) ON CONFLICT(season,player) DO UPDATE SET rating=excluded.rating,wins=wins+excluded.wins,losses=losses+excluded.losses,draws=draws+excluded.draws",(season,pid,rating,int(winner==pid),int(winner is not None and winner!=pid),int(winner is None)))
    def _world_boss_view(self,db,pid,now):
        week=world_boss_week(now)
        day=now//86400
        total=db.execute("SELECT COALESCE(SUM(damage),0) FROM world_boss_hits WHERE week=?",(week,)).fetchone()[0]
        mine=db.execute("SELECT COALESCE(SUM(damage),0),COUNT(*) FROM world_boss_hits WHERE week=? AND player=?",(week,pid)).fetchone()
        today=db.execute("SELECT COUNT(*) FROM world_boss_hits WHERE week=? AND player=? AND day=?",(week,pid,day)).fetchone()[0]
        percent=min(100,int(100*total//WORLD_BOSS_HP))
        players=db.execute("SELECT p.id,p.name,SUM(h.damage) damage FROM world_boss_hits h JOIN players p ON p.id=h.player WHERE h.week=? AND p.banned=0 GROUP BY p.id ORDER BY damage DESC,p.id LIMIT 10",(week,)).fetchall()
        guilds=db.execute("SELECT g.id,g.name,SUM(h.damage) damage,COUNT(DISTINCT h.player) fighters FROM world_boss_hits h JOIN guilds g ON g.id=h.guild WHERE h.week=? GROUP BY g.id ORDER BY damage DESC,g.id LIMIT 10",(week,)).fetchall()
        participated=mine[1]>0
        return {"week":week,"region":week%5,"max_hp":WORLD_BOSS_HP,"damage":total,"percent":percent,"defeated":total>=WORLD_BOSS_HP,
            "tiers":[percent>=t for t in WORLD_BOSS_TIERS],"eligible_tiers":[participated and percent>=t for t in WORLD_BOSS_TIERS],
            "my_damage":mine[0],"my_hits":mine[1],"hits_left_today":max(0,WORLD_BOSS_DAILY_HITS-today),"hit_cap":WORLD_BOSS_HIT_CAP,
            "top_players":[dict(x) for x in players],"top_guilds":[dict(x) for x in guilds]}
    def _world_boss(self,db,method,path,body,pid,now):
        if method=="GET" and path=="/worldboss": return self._world_boss_view(db,pid,now)
        if method!="POST" or path!="/worldboss/hit": fail(404,"Unknown world boss endpoint")
        damage=body.get("damage")
        if type(damage) is not int or not 1<=damage<=WORLD_BOSS_HIT_CAP: fail(400,"Invalid damage")
        week=world_boss_week(now)
        day=now//86400
        if db.execute("SELECT COUNT(*) FROM world_boss_hits WHERE week=? AND player=? AND day=?",(week,pid,day)).fetchone()[0]>=WORLD_BOSS_DAILY_HITS:
            fail(429,"No world boss attempts left today")
        total=db.execute("SELECT COALESCE(SUM(damage),0) FROM world_boss_hits WHERE week=?",(week,)).fetchone()[0]
        if total>=WORLD_BOSS_HP: fail(409,"World boss already defeated this week")
        guild=self._member(db,pid)
        db.execute("INSERT INTO world_boss_hits(week,day,player,guild,damage) VALUES(?,?,?,?,?)",(week,day,pid,guild["id"] if guild else None,min(damage,WORLD_BOSS_HP-total)))
        return self._world_boss_view(db,pid,now)
    def _member(self,db,pid):
        return db.execute("SELECT g.id,g.name,g.owner,CASE WHEN g.owner=m.player THEN 'leader' WHEN m.officer=1 THEN 'officer' ELSE 'member' END role FROM guilds g JOIN members m ON g.id=m.guild WHERE m.player=?",(pid,)).fetchone()
    def _friend(self,db,pid,target):
        lo,hi=sorted((pid,target))
        return db.execute("SELECT * FROM friends WHERE lo=? AND hi=?",(lo,hi)).fetchone()
    def _target(self,db,body,pid):
        target=body.get("player")
        if type(target) is not int or target==pid or not 1<=target<=2**53-1: fail(400,"Invalid player ID")
        if not db.execute("SELECT id FROM players WHERE id=?",(target,)).fetchone(): fail(404,"Player not found")
        return target
    def _lobby(self,db,pid,now):
        return db.execute("SELECT l.* FROM lobbies l JOIN lobby_members m ON l.id=m.lobby WHERE m.player=? AND l.expires>?",(pid,now)).fetchone()
    def _lobby_view(self,db,pid,now):
        lobby=self._lobby(db,pid,now)
        invites=db.execute("SELECT l.id,p.name,l.expires FROM lobby_invites i JOIN lobbies l ON l.id=i.lobby JOIN players p ON p.id=l.owner WHERE i.player=? AND i.expires>? AND l.expires>? ORDER BY l.id LIMIT 30",(pid,now,now)).fetchall()
        if not lobby: return {"lobby":None,"invites":[dict(x) for x in invites],"arena_active":self.arena.active(pid)}
        members=db.execute("SELECT p.id,p.name,m.ready FROM lobby_members m JOIN players p ON p.id=m.player WHERE m.lobby=? ORDER BY CASE WHEN p.id=? THEN 0 ELSE 1 END,p.name",(lobby["id"],lobby["owner"])).fetchall()
        return {"lobby":dict(lobby,you=pid,members=[dict(x) for x in members]),"invites":[dict(x) for x in invites]}
    def _clear_lobbies(self,db,now):
        db.execute("DELETE FROM lobby_invites WHERE expires<=?",(now,))
        db.execute("DELETE FROM lobbies WHERE expires<=?",(now,))
    def _social(self,db,method,path,body,pid,now):
        if method=="GET" and path=="/friends":
            rows=db.execute("SELECT p.id,p.name,f.sender,f.accepted FROM friends f JOIN players p ON p.id=CASE WHEN f.lo=? THEN f.hi ELSE f.lo END WHERE f.lo=? OR f.hi=? ORDER BY p.name",(pid,pid,pid)).fetchall()
            return {"friends":[{"id":r["id"],"name":r["name"],"state":"accepted" if r["accepted"] else "outgoing" if r["sender"]==pid else "incoming"} for r in rows]}
        if method=="POST" and path=="/friends/search":
            name=body.get("name")
            if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_]{3,20}",name): fail(400,"Invalid player name")
            row=db.execute("SELECT id,name FROM players WHERE name=? AND id!=?",(name,pid)).fetchone()
            return {"found":dict(row) if row else None}
        if method=="POST" and path in ("/friends/request","/friends/accept","/friends/remove"):
            target=self._target(db,body,pid)
            row=self._friend(db,pid,target)
            lo,hi=sorted((pid,target))
            if path=="/friends/request":
                if row: fail(409,"Friend request already exists")
                for person in (pid,target):
                    if db.execute("SELECT COUNT(*) FROM friends WHERE lo=? OR hi=?",(person,person)).fetchone()[0]>=100: fail(409,"Friend list full")
                db.execute("INSERT INTO friends VALUES(?,?,?,0)",(lo,hi,pid))
            elif path=="/friends/accept":
                if not row or row["accepted"] or row["sender"]==pid: fail(409,"No incoming request")
                db.execute("UPDATE friends SET accepted=1 WHERE lo=? AND hi=?",(lo,hi))
            else:
                if not row: fail(404,"Friend not found")
                db.execute("DELETE FROM friends WHERE lo=? AND hi=?",(lo,hi))
                db.execute("DELETE FROM lobby_invites WHERE (player=? AND lobby IN (SELECT id FROM lobbies WHERE owner=?)) OR (player=? AND lobby IN (SELECT id FROM lobbies WHERE owner=?))",(pid,target,target,pid))
            return {"ok":True}
        if method=="GET" and path=="/lobby/current": return self._lobby_view(db,pid,now)
        if method=="POST" and path.startswith("/lobby/"):
            self._clear_lobbies(db,now)
            lobby=self._lobby(db,pid,now)
            if path=="/lobby/create":
                if lobby: fail(409,"Already in a lobby")
                lid=db.execute("INSERT INTO lobbies(owner,expires) VALUES(?,?)",(pid,now+1800)).lastrowid
                db.execute("INSERT INTO lobby_members(player,lobby) VALUES(?,?)",(pid,lid))
            elif path=="/lobby/join":
                lid=body.get("id")
                if type(lid) is not int or not 1<=lid<=2**53-1: fail(400,"Invalid lobby ID")
                if lobby: fail(409,"Already in a lobby")
                invited=db.execute("SELECT l.owner FROM lobby_invites i JOIN lobbies l ON i.lobby=l.id WHERE i.player=? AND i.lobby=? AND i.expires>? AND l.expires>?",(pid,lid,now,now)).fetchone()
                if not invited: fail(403,"Invitation required")
                friendship=self._friend(db,pid,invited["owner"])
                if not friendship or not friendship["accepted"]: fail(403,"Friendship required")
                if db.execute("SELECT COUNT(*) FROM lobby_members WHERE lobby=?",(lid,)).fetchone()[0]>=4: fail(409,"Lobby full")
                db.execute("INSERT INTO lobby_members(player,lobby) VALUES(?,?)",(pid,lid))
                db.execute("DELETE FROM lobby_invites WHERE lobby=? AND player=?",(lid,pid))
                db.execute("UPDATE lobby_members SET ready=0 WHERE lobby=?",(lid,))
            else:
                if not lobby: fail(404,"No lobby")
                lid=lobby["id"]
                if path=="/lobby/invite":
                    if lobby["owner"]!=pid: fail(403,"Host required")
                    target=self._target(db,body,pid)
                    friend=self._friend(db,pid,target)
                    if not friend or not friend["accepted"]: fail(403,"Accepted friend required")
                    if self._lobby(db,target,now): fail(409,"Player already in a lobby")
                    if db.execute("SELECT COUNT(*) FROM lobby_invites WHERE lobby=?",(lid,)).fetchone()[0]>=30 and not db.execute("SELECT 1 FROM lobby_invites WHERE lobby=? AND player=?",(lid,target)).fetchone(): fail(409,"Invitation limit")
                    db.execute("INSERT INTO lobby_invites VALUES(?,?,?) ON CONFLICT(lobby,player) DO UPDATE SET expires=excluded.expires",(lid,target,min(now+300,lobby["expires"])))
                elif path=="/lobby/ready":
                    ready=body.get("ready")
                    if type(ready) is not bool: fail(400,"Invalid ready state")
                    db.execute("UPDATE lobby_members SET ready=? WHERE player=?",(int(ready),pid))
                elif path=="/lobby/leave":
                    db.execute("DELETE FROM lobby_members WHERE player=?",(pid,))
                    if lobby["owner"]==pid:
                        # Old invitations do not transfer to a new host.
                        db.execute("DELETE FROM lobby_invites WHERE lobby=?",(lid,))
                        successor=db.execute("SELECT player FROM lobby_members WHERE lobby=? ORDER BY player LIMIT 1",(lid,)).fetchone()
                        if successor: db.execute("UPDATE lobbies SET owner=? WHERE id=?",(successor[0],lid))
                        else: db.execute("DELETE FROM lobbies WHERE id=?",(lid,))
                    db.execute("UPDATE lobby_members SET ready=0 WHERE lobby=?",(lid,))
                elif path=="/lobby/arena":
                    if lobby["owner"]!=pid: fail(403,"Host required")
                    mode=body.get("mode")
                    if mode not in ("pvp","coop","tdm"): fail(400,"Invalid arena mode")
                    members=db.execute("SELECT p.id,p.name,m.ready FROM lobby_members m JOIN players p ON p.id=m.player WHERE m.lobby=? ORDER BY p.id",(lid,)).fetchall()
                    if not 2<=len(members)<=4 or (mode=="tdm" and len(members)!=4) or not all(m["ready"] for m in members): fail(409,"Arena requires two to four ready players; TDM requires four")
                    db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                    if any(self._match(db,m["id"]) for m in members): fail(409,"Player already in matchmaking or a match")
                    try: self.arena.create([(m["id"],m["name"]) for m in members],mode)
                    except ArenaError as e: fail(409,str(e))
                    db.execute("DELETE FROM lobbies WHERE id=?",(lid,))
                    return self.arena.snapshot(pid)
                elif path=="/lobby/start":
                    if lobby["owner"]!=pid: fail(403,"Host required")
                    members=db.execute("SELECT player,ready FROM lobby_members WHERE lobby=? ORDER BY player",(lid,)).fetchall()
                    if len(members)!=2 or not all(m["ready"] for m in members): fail(409,"Private duel requires exactly two ready players")
                    db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                    if any(self._match(db,m["player"]) or self.arena.active(m["player"]) for m in members): fail(409,"Player already in matchmaking or a match")
                    first,second=[m["player"] for m in members]
                    mid=db.execute("INSERT INTO matches(a,b,status,next,deadline,private) VALUES(?,?,'active',?,?,1)",(first,second,secrets.choice([first,second]),now+90)).lastrowid
                    db.execute("DELETE FROM lobbies WHERE id=?",(lid,))
                    return self._match_view(db,db.execute("SELECT * FROM matches WHERE id=?",(mid,)).fetchone(),pid)
                else: fail(404,"Unknown lobby endpoint")
            return self._lobby_view(db,pid,now)
        fail(404,"Unknown social endpoint")
    def dispatch(self,method,path,body=None,token="",now=None,query=None):
        body={} if body is None else body
        if not isinstance(body,dict): fail(400,"Invalid request")
        now=int(time.time()) if now is None else now
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE" if method=="POST" else "BEGIN")
            if method=="GET" and path=="/health": return {"status":"ok","protocol":4}
            if path.startswith("/admin/api/"): return admin_api.dispatch(self,db,method,path,body,token,now,query or {})
            if method=="GET" and path=="/config": return services.public_config(db)
            if method=="GET" and path=="/version.json": return services.version_info(db)
            if services.config(db)["maintenance"]: fail(503,"Maintenance, please try again later")
            if method=="GET" and path=="/ranked":
                season=season_id(now)
                rows=db.execute("SELECT p.id,p.name,s.rating,s.wins,s.losses,s.draws FROM season_stats s JOIN players p ON p.id=s.player WHERE s.season=? AND p.banned=0 AND p.deleted=0 ORDER BY s.rating DESC,s.wins DESC,p.id LIMIT 50",(season,)).fetchall()
                return {"season":season,"ranked":[dict(x,league=league(x["rating"])) for x in rows]}
            if method=="GET" and path=="/leaderboards":
                players=db.execute("SELECT id,name,wins,losses FROM players WHERE wins+losses>0 AND banned=0 AND deleted=0 ORDER BY wins DESC,losses ASC,id LIMIT 50").fetchall()
                guilds=db.execute("SELECT g.id,g.name,COUNT(m.player) members,COALESCE(SUM(p.wins),0) wins FROM guilds g JOIN members m ON m.guild=g.id JOIN players p ON p.id=m.player GROUP BY g.id ORDER BY wins DESC,g.id LIMIT 50").fetchall()
                return {"players":[public_player(x) for x in players],"guilds":[dict(x) for x in guilds]}
            if method=="POST" and path in ("/register","/login"):
                name,password=body.get("name"),body.get("password")
                if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_]{3,20}",name) or not isinstance(password,str) or not 10<=len(password)<=128:
                    fail(400,"Name: 3-20 letters/numbers/underscore; password: 10-128 characters")
                row=db.execute("SELECT * FROM players WHERE name=?",(name,)).fetchone()
                if path=="/register":
                    if row or name.lower().startswith("deleted_"): fail(409,"Name unavailable")
                    pid=db.execute("INSERT INTO players(name,password,created,last_seen) VALUES(?,?,?,?)",(name,password_hash(password),now,now)).lastrowid
                else:
                    if not row or row["deleted"]:
                        password_hash(password,"0"*32)
                        fail(401,"Invalid credentials")
                    if not password_ok(row["password"],password): fail(401,"Invalid credentials")
                    if row["banned"]: fail(403,"Account suspended")
                    pid=row["id"]
                services.touch(db,pid,now)
                return self._session(db,pid,now)
            pid=self._identity(db,token,now)
            result=services.dispatch(self,db,method,path,body,pid,now,token_hash(token))
            if result is not None: return result
            if path.startswith("/arena/"):
                try:
                    if method=="GET" and path=="/arena/current": return self.arena.snapshot(pid)
                    if method=="POST" and path=="/arena/input": return self.arena.input(pid,body)
                    if method=="POST" and path=="/arena/leave": return self.arena.leave(pid)
                except ArenaError as e: fail(409,str(e))
                fail(404,"Unknown arena endpoint")
            if path.startswith(("/friends","/lobby/")):
                return self._social(db,method,path,body,pid,now)
            if path in ("/worldboss","/worldboss/hit"):
                return self._world_boss(db,method,path,body,pid,now)
            if method=="GET" and path=="/me":
                row=db.execute("SELECT * FROM players WHERE id=?",(pid,)).fetchone()
                guild=self._member(db,pid)
                return {"player":public_player(row),"guild":dict(guild) if guild else None,"season":season_id(now),"rank":self._rank(db,pid,season_id(now))}
            if method=="POST" and path=="/logout":
                db.execute("DELETE FROM sessions WHERE token=?",(token_hash(token),))
                return {"ok":True}
            if method=="GET" and path=="/guilds":
                rows=db.execute("SELECT g.id,g.name,COUNT(m.player) members FROM guilds g JOIN members m ON g.id=m.guild GROUP BY g.id ORDER BY g.name LIMIT 100").fetchall()
                return {"guilds":[dict(x) for x in rows]}
            if method=="POST" and path=="/guild/create":
                name=body.get("name")
                if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9 _-]{3,24}",name) or name.strip()!=name: fail(400,"Invalid guild name")
                if self._member(db,pid): fail(409,"Already in a guild")
                if db.execute("SELECT id FROM guilds WHERE name=?",(name,)).fetchone(): fail(409,"Guild name unavailable")
                gid=db.execute("INSERT INTO guilds(name,owner) VALUES(?,?)",(name,pid)).lastrowid
                db.execute("INSERT INTO members(player,guild) VALUES(?,?)",(pid,gid))
                return {"ok":True,"guild_id":gid}
            if method=="POST" and path=="/guild/join":
                gid=body.get("id")
                if type(gid) is not int or gid<1: fail(400,"Invalid guild ID")
                if self._member(db,pid): fail(409,"Already in a guild")
                if not db.execute("SELECT id FROM guilds WHERE id=?",(gid,)).fetchone(): fail(404,"Guild not found")
                if db.execute("SELECT COUNT(*) FROM members WHERE guild=?",(gid,)).fetchone()[0]>=30: fail(409,"Guild full")
                db.execute("INSERT INTO members(player,guild) VALUES(?,?)",(pid,gid))
                return {"ok":True}
            if method=="GET" and path=="/guild/roster":
                guild=self._member(db,pid)
                if not guild: fail(404,"Not in a guild")
                rows=db.execute("SELECT p.id,p.name,p.wins,CASE WHEN g.owner=p.id THEN 'leader' WHEN m.officer=1 THEN 'officer' ELSE 'member' END role FROM members m JOIN players p ON p.id=m.player JOIN guilds g ON g.id=m.guild WHERE m.guild=? ORDER BY CASE WHEN g.owner=p.id THEN 0 WHEN m.officer=1 THEN 1 ELSE 2 END,p.name",(guild["id"],)).fetchall()
                return {"guild":dict(guild),"roster":[dict(x) for x in rows]}
            if method=="POST" and path in ("/guild/promote","/guild/demote","/guild/kick"):
                guild=self._member(db,pid)
                target=body.get("player")
                if not guild or guild["role"]=="member": fail(403,"Guild permission required")
                if type(target) is not int or target==pid: fail(400,"Invalid member")
                member=db.execute("SELECT officer FROM members WHERE player=? AND guild=?",(target,guild["id"])).fetchone()
                if not member or target==guild["owner"]: fail(403,"Target not allowed")
                if path=="/guild/kick":
                    if guild["role"]=="officer" and member["officer"]: fail(403,"Cannot kick another officer")
                    db.execute("DELETE FROM members WHERE player=? AND guild=?",(target,guild["id"]))
                else:
                    if guild["role"]!="leader": fail(403,"Leader required")
                    db.execute("UPDATE members SET officer=? WHERE player=? AND guild=?",(int(path=="/guild/promote"),target,guild["id"]))
                return {"ok":True}
            if method=="POST" and path=="/guild/leave":
                guild=self._member(db,pid)
                if not guild: fail(409,"Not in a guild")
                db.execute("DELETE FROM members WHERE player=?",(pid,))
                if guild["owner"]==pid:
                    successor=db.execute("SELECT player FROM members WHERE guild=? ORDER BY officer DESC,player LIMIT 1",(guild["id"],)).fetchone()
                    if successor:
                        db.execute("UPDATE guilds SET owner=? WHERE id=?",(successor[0],guild["id"]))
                        db.execute("UPDATE members SET officer=0 WHERE player=?",(successor[0],))
                    else: db.execute("DELETE FROM guilds WHERE id=?",(guild["id"],))
                return {"ok":True}
            if method=="GET" and path=="/match/current":
                return self._match_view(db,self._latest(db,pid),pid)
            if method=="POST" and path=="/match/find":
                if self.arena.active(pid): fail(409,"Already in an arena")
                db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                existing=self._match(db,pid)
                if existing: return self._match_view(db,existing,pid)
                waiting=db.execute("SELECT * FROM matches WHERE status='waiting' AND a!=? ORDER BY id LIMIT 1",(pid,)).fetchone()
                if waiting:
                    mid=waiting["id"]
                    db.execute("UPDATE matches SET b=?,status='active',next=?,deadline=?,season=? WHERE id=?",(pid,secrets.choice([pid,waiting["a"]]),now+90,season_id(now),mid))
                else: mid=db.execute("INSERT INTO matches(a,deadline) VALUES(?,?)",(pid,now+300)).lastrowid
                return self._match_view(db,db.execute("SELECT * FROM matches WHERE id=?",(mid,)).fetchone(),pid)
            if method=="POST" and path in ("/match/action","/match/leave","/match/timeout"):
                row=self._match(db,pid)
                if not row or type(body.get("id")) is not int or body["id"]!=row["id"]: fail(404,"Active match not found")
                if path=="/match/leave":
                    if row["status"]=="waiting": db.execute("UPDATE matches SET status='cancelled' WHERE id=?",(row["id"],))
                    else: self._finish(db,row,row["b"] if pid==row["a"] else row["a"],"forfeit")
                elif path=="/match/timeout":
                    if row["status"]!="active" or row["next"]==pid or now<row["deadline"]: fail(409,"Opponent has time remaining")
                    self._finish(db,row,pid,"timeout")
                else:
                    if row["status"]!="active" or row["next"]!=pid or type(body.get("turn")) is not int or body["turn"]!=row["turn"]: fail(409,"Not your current turn")
                    if now>=row["deadline"]: fail(409,"Turn expired")
                    action=body.get("action")
                    if action not in ("attack","guard","charge"): fail(400,"Unknown action")
                    side,other=("a","b") if pid==row["a"] else ("b","a")
                    state={k:row[k] for k in ("hp_a","hp_b","guard_a","guard_b","charge_a","charge_b")}
                    if action=="attack":
                        damage=18+state["charge_"+side]*8
                        if state["guard_"+other]: damage//=2
                        state["hp_"+other]=max(0,state["hp_"+other]-damage)
                        state["guard_"+other]=0
                        state["charge_"+side]=0
                    elif action=="guard": state["guard_"+side]=1
                    else: state["charge_"+side]=min(2,state["charge_"+side]+1)
                    turn=row["turn"]+1
                    opponent=row[other]
                    db.execute("UPDATE matches SET hp_a=?,hp_b=?,guard_a=?,guard_b=?,charge_a=?,charge_b=?,turn=?,next=?,deadline=?,last=? WHERE id=?",(*state.values(),turn,opponent,now+90,action,row["id"]))
                    if state["hp_"+other]==0: self._finish(db,row,pid,"knockout")
                    elif turn>=40:
                        winner=row["a"] if state["hp_a"]>state["hp_b"] else row["b"] if state["hp_b"]>state["hp_a"] else None
                        self._finish(db,row,winner,"turn limit")
                return self._match_view(db,db.execute("SELECT * FROM matches WHERE id=?",(row["id"],)).fetchone(),pid)
            fail(404,"Unknown endpoint")
ADMIN_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),"admin")
ADMIN_FILES={"/admin":("index.html","text/html; charset=utf-8"),"/admin/":("index.html","text/html; charset=utf-8"),
    "/admin/app.js":("app.js","text/javascript; charset=utf-8"),"/admin/style.css":("style.css","text/css; charset=utf-8")}
ADMIN_CSP="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
def body_limit(path):
    return 262144 if path=="/save" else 8192
def local_client(address):
    return address in ("127.0.0.1","::1","::ffff:127.0.0.1")
def serve(path,host,port,origins,test_payments=False,admin_remote=False):
    game=Game(path,test_payments)
    class Handler(BaseHTTPRequestHandler):
        server_version="DestroyEverything"
        sys_version=""
        def log_message(self,format,*args):
            pass
        def _headers(self,content_type,length):
            self.send_header("Content-Type",content_type)
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Length",str(length))
        def _send(self,status,body):
            encoded=json.dumps(body).encode()
            self.send_response(status)
            self._headers("application/json",len(encoded))
            origin=self.headers.get("Origin")
            if origin in origins and not self.path.startswith("/admin"): self.send_header("Access-Control-Allow-Origin",origin)
            self.send_header("Vary","Origin")
            self.end_headers()
            self.wfile.write(encoded)
        def _static(self,name,content_type):
            with open(os.path.join(ADMIN_DIR,name),"rb") as f: data=f.read()
            self.send_response(200)
            self._headers(content_type,len(data))
            self.send_header("Content-Security-Policy",ADMIN_CSP)
            self.send_header("X-Frame-Options","DENY")
            self.end_headers()
            self.wfile.write(data)
        def do_OPTIONS(self):
            if self.headers.get("Origin") not in origins or self.path.startswith("/admin"): return self._send(403,{"error":"Origin not allowed"})
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin",self.headers["Origin"])
            self.send_header("Access-Control-Allow-Methods","GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers","Authorization, Content-Type")
            self.send_header("Vary","Origin")
            self.end_headers()
        def _handle(self):
            try:
                parts=urlsplit(self.path)
                path=parts.path
                if path.startswith("/admin"):
                    # The dashboard answers only on this machine unless --admin-remote is given (then use TLS!).
                    if not admin_remote and not local_client(self.client_address[0]): fail(404,"Unknown endpoint")
                    if self.headers.get("Origin") and self.headers.get("Origin")!="http://"+str(self.headers.get("Host","")) and self.headers.get("Origin")!="https://"+str(self.headers.get("Host","")): fail(403,"Origin not allowed")
                    if self.command=="GET" and path in ADMIN_FILES: return self._static(*ADMIN_FILES[path])
                else:
                    origin=self.headers.get("Origin")
                    if origin and origin not in origins: fail(403,"Origin not allowed")
                body={}
                if self.command=="POST":
                    length=int(self.headers.get("Content-Length","0"))
                    if not 0<=length<=body_limit(path): fail(413,"Request too large")
                    body=json.loads(self.rfile.read(length) or b"{}")
                auth=self.headers.get("Authorization","")
                token=auth[7:] if auth.startswith("Bearer ") else ""
                self._send(200,game.dispatch(self.command,path,body,token,query=parse_qs(parts.query)))
            except APIError as e: self._send(e.status,dict(getattr(e,"extra",{}),error=e.message))
            except (ValueError,UnicodeError,OverflowError): self._send(400,{"error":"Invalid request"})
            except sqlite3.Error: self._send(503,{"error":"Database unavailable"})
        do_GET=do_POST=_handle
    stop=threading.Event()
    worker=threading.Thread(target=game.arena.run,args=(stop,),daemon=True)
    worker.start()
    try:
        ThreadingHTTPServer((host,port),Handler).serve_forever()
    finally:
        stop.set()
        worker.join(timeout=2)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Destroy Everything server (local test server, admin dashboard at /admin)")
    parser.add_argument("--db",default=os.getenv("DESTROY_DB","destroy-online.sqlite3"))
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8080)
    parser.add_argument("--test-payments",action="store_true",help="allow test orders without real money (never on a public server)")
    parser.add_argument("--admin-remote",action="store_true",help="answer /admin from other machines too (only behind TLS)")
    parser.add_argument("--create-admin",metavar="NAME",help="create an admin account and exit; password from DESTROY_ADMIN_PASSWORD or prompt")
    parser.add_argument("--role",default="owner",choices=admin_api.ROLES)
    args=parser.parse_args()
    if args.create_admin:
        import getpass
        password=os.getenv("DESTROY_ADMIN_PASSWORD") or getpass.getpass("Password for %s (12+ characters): " % args.create_admin)
        game=Game(args.db)
        try:
            with game.connect() as db:
                aid=admin_api.create_admin(db,args.create_admin,password,args.role)
                admin_api.audit(db,{"id":None,"name":"console","now":int(time.time())},"admin_create","admin:%d" % aid,"%s (%s)" % (args.create_admin,args.role))
        except APIError as e:
            sys.exit("Error: "+e.message)
        print("Admin %s (%s) created. Dashboard: http://127.0.0.1:%d/admin" % (args.create_admin,args.role,args.port))
        sys.exit(0)
    print("Destroy Everything server on http://%s:%d  (dashboard: /admin, test payments: %s)" % (args.host,args.port,"on" if args.test_payments else "off"),flush=True)
    serve(args.db,args.host,args.port,{x for x in os.getenv("DESTROY_ORIGINS","").split(",") if x},args.test_payments,args.admin_remote)
