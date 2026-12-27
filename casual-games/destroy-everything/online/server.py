"""Destroy Everything independent online prototype. Python 3.11+, SQLite, no dependencies."""
import argparse
import sys
sys.modules.setdefault("server",sys.modules[__name__])
import hashlib
import json
import os
import re
import secrets
import signal
import sqlite3
import time
import threading
import traceback
from arena import ArenaHub,ArenaError
from common import APIError,fail,password_hash,password_ok,token_hash,day_of
import services
import store
import community
import google_api
import admin_api
import live
import gate
import db as dbx
def db_is_pg(db): return getattr(db,"postgres",False)
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS players(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
 password TEXT NOT NULL, wins INTEGER NOT NULL DEFAULT 0, losses INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS serving(id INTEGER PRIMARY KEY, copy TEXT NOT NULL, since INTEGER NOT NULL);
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
CREATE TABLE IF NOT EXISTS device_codes(
 secret TEXT PRIMARY KEY, code TEXT NOT NULL UNIQUE, player INTEGER REFERENCES players(id), expires INTEGER NOT NULL);
"""
SESSION_SHORT=86400
SESSION_LONG=30*86400      # "stay signed in"
DEVICE_CODE_SECONDS=600
# Nobody may pose as the team.
RESERVED=re.compile(r"^(admin|support|moderator|system|official|offiziell|deleted_|destroyeverything)",re.I)
def valid_name(name):
    return isinstance(name,str) and re.fullmatch(r"[A-Za-z0-9_]{3,20}",name) is not None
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
    def __init__(self,path,test_payments=False,realtime=True):
        # path: SQLite file, or a postgres:// URL (hosted, e.g. Vercel + Neon).
        self.path=path
        self.test_payments=bool(test_payments)
        # Live arenas run in this process at 20 Hz; a serverless host (Vercel) cannot keep them.
        self.realtime=bool(realtime)
        self.arena=ArenaHub()
        self.refunds_checked=0  # last time Google was asked for refunds
        self.nameless=0         # requests from outside whose sender the host did not tell (see gate.py)
        with self.connect() as db:
            # Several serverless instances may start at once: only one migrates at a time.
            if db_is_pg(db): db.execute("SELECT pg_advisory_xact_lock(4243)")
            db.executescript(dbx.schema(SCHEMA,db_is_pg(db)))
            dbx.add_column(db,"matches","season","TEXT")
            dbx.add_column(db,"lobbies","code","TEXT NOT NULL DEFAULT ''")
            dbx.add_column(db,"matches","private","INTEGER NOT NULL DEFAULT 0")
            dbx.add_column(db,"members","officer","INTEGER NOT NULL DEFAULT 0")
            services.migrate(db)
            store.migrate(db,int(time.time()))
            community.migrate(db)
            google_api.migrate(db)
            admin_api.migrate(db)
    def connect(self):
        return dbx.connect(self.path)
    # Some hosts (Render) start the new copy of the server while the old one still runs, and send visitors to the new one
    # once it answers. Fights live in memory, so the old copy has to notice and let its players go.
    def take_over(self,copy):
        with self.connect() as db:
            dbx.lock_writes(db,"POST")
            db.execute("INSERT INTO serving(id,copy,since) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET copy=excluded.copy,since=excluded.since",(copy,int(time.time())))
    def in_charge(self,copy):
        with self.connect() as db: return db.execute("SELECT copy FROM serving WHERE id=1").fetchone()[0]==copy
    def _session(self,db,pid,now,remember=False):
        token=secrets.token_urlsafe(32)
        expires=now+(SESSION_LONG if remember is True else SESSION_SHORT)
        db.execute("DELETE FROM sessions WHERE expires<=?",(now,))
        db.execute("INSERT INTO sessions VALUES(?,?,?)",(token_hash(token),pid,expires))
        return {"token":token,"expires":expires}
    def _new_player(self,db,name,password,now,client,has_password=True):
        if not valid_name(name): fail(400,"Name: 3-20 letters/numbers/underscore; password: 10-128 characters")
        if RESERVED.match(name) or db.execute("SELECT id FROM players WHERE name=?",(name,)).fetchone(): fail(409,"Name unavailable")
        if client:
            # At most 20 new accounts per address and day. Only a hash that changes every day is kept.
            key="reg:%d:%s" % (day_of(now),hashlib.sha256(("%d|%s" % (day_of(now),gate.group(client))).encode()).hexdigest()[:32])
            db.execute("DELETE FROM login_failures WHERE key LIKE 'reg:%' AND key NOT LIKE ?",("reg:%d:%%" % day_of(now),))
            admin_api.check_lock(db,key,now)
            admin_api.record_failure(db,key,now,20,86400)
        return db.execute("INSERT INTO players(name,password,created,last_seen,has_password) VALUES(?,?,?,?,?)",(name,password_hash(password),now,now,int(has_password))).lastrowid
    def _enter(self,db,path,body,now,client,checked):
        """Everything that works without being signed in: register, sign in, Google, lost password, app code."""
        remember=body.get("remember") is True
        if path in ("/register","/login"):
            name,password=body.get("name"),body.get("password")
            if not valid_name(name) or not isinstance(password,str) or not 10<=len(password)<=128:
                fail(400,"Name: 3-20 letters/numbers/underscore; password: 10-128 characters")
            if path=="/register":
                pid=self._new_player(db,name,password,now,client)
                services.touch(db,pid,now)
                return dict(self._session(db,pid,now,remember),recovery_code=services.new_recovery(db,pid))
            row=db.execute("SELECT * FROM players WHERE name=?",(name,)).fetchone()
            key="player:"+name.lower()
            admin_api.check_lock(db,key,now)
            if not row or row["deleted"]: password_hash(password,"0"*32)
            if not row or row["deleted"] or not password_ok(row["password"],password):
                admin_api.record_failure(db,key,now,admin_api.PLAYER_LOCK_FAILS,admin_api.PLAYER_LOCK_SECONDS)
                raise admin_api._commit_then(401,"Invalid credentials")
            admin_api.clear_failures(db,key)
            if row["banned"]: fail(403,"Account suspended")
            services.touch(db,row["id"],now)
            return self._session(db,row["id"],now,remember)
        if path=="/recover":
            name,code=body.get("name"),body.get("code")
            if not valid_name(name) or not isinstance(code,str) or not 10<=len(code)<=60: fail(400,"Invalid request")
            if not services.valid_password(body.get("new")): fail(400,"Password: 10-128 characters")
            key="recover:"+name.lower()
            admin_api.check_lock(db,key,now)
            row=db.execute("SELECT * FROM players WHERE name=? AND deleted=0",(name,)).fetchone()
            code=re.sub(r"[^A-Z0-9]+","-",code.strip().upper())
            if not row or not row["recovery"]: password_hash(code,"0"*32)
            if not row or not row["recovery"] or not password_ok(row["recovery"],code):
                admin_api.record_failure(db,key,now,5,3600)
                raise admin_api._commit_then(401,"Name or recovery code is wrong")
            if row["banned"]: fail(403,"Account suspended")
            admin_api.clear_failures(db,key)
            admin_api.clear_failures(db,"player:"+name.lower())
            db.execute("UPDATE players SET password=?,has_password=1 WHERE id=?",(password_hash(body["new"]),row["id"]))
            db.execute("DELETE FROM sessions WHERE player=?",(row["id"],))
            services.touch(db,row["id"],now)
            return dict(self._session(db,row["id"],now,remember),recovery_code=services.new_recovery(db,row["id"]))
        if path=="/auth/google":
            row=db.execute("SELECT player FROM identities WHERE provider='google' AND subject=?",(checked,)).fetchone()
            if row:
                services.touch(db,row[0],now)
                return self._session(db,row[0],now,remember)
            if not body.get("name"):
                error=APIError(404,"Choose a player name")
                error.extra={"name_required":True}
                raise error
            pid=self._new_player(db,body.get("name"),secrets.token_hex(24),now,client,False)
            db.execute("INSERT INTO identities VALUES('google',?,?,?)",(checked,pid,now))
            services.touch(db,pid,now)
            return self._session(db,pid,now,remember)
        if path=="/auth/device/start":
            # The app shows a short code, the player confirms it on the website (no typing of passwords in the app).
            db.execute("DELETE FROM device_codes WHERE expires<=?",(now,))
            if db.execute("SELECT COUNT(*) FROM device_codes").fetchone()[0]>=5000: fail(429,"Please try again in a few minutes")
            secret,code=secrets.token_urlsafe(32),store.random_code()[:9]
            db.execute("INSERT INTO device_codes VALUES(?,?,NULL,?)",(token_hash(secret),code,now+DEVICE_CODE_SECONDS))
            return {"secret":secret,"code":code,"expires":now+DEVICE_CODE_SECONDS}
        if path=="/auth/device/poll":
            if not isinstance(body.get("secret"),str) or len(body["secret"])>100: fail(400,"Invalid request")
            row=db.execute("SELECT * FROM device_codes WHERE secret=? AND expires>?",(token_hash(body["secret"]),now)).fetchone()
            if not row: fail(410,"This code has expired")
            if row["player"] is None: return {"pending":True}
            db.execute("DELETE FROM device_codes WHERE secret=?",(row["secret"],))
            services.touch(db,row["player"],now)
            return self._session(db,row["player"],now,True)
        fail(404,"Unknown endpoint")
    def _ask_google(self,method,path,body,token,now):
        """Calls to Google happen here, before a database transaction starts (they can take seconds)."""
        if method!="POST": return None
        if path in ("/auth/google","/account/google/link"): return google_api.subject_of(body.get("credential"),now)
        if path!="/shop/google/verify": return None
        if not google_api.play_ready(): fail(501,"Google Play purchase verification is not configured")
        with self.connect() as db:
            row=db.execute("SELECT player FROM sessions WHERE token=? AND expires>?",(token_hash(token),now)).fetchone()
            offer=store.by_play_id(db,str(body.get("play_id",""))[:80])
        if not row: fail(401,"Sign in required")
        if not offer: fail(404,"Unknown product")
        return dict(google_api.purchase(offer["play_id"],body.get("purchase_token"),row["player"],now),product=offer)
    def check_refunds(self,now=None):
        """Whoever got their money back at Google loses the look as well. Runs every hour."""
        now=int(time.time()) if now is None else now
        gone=google_api.voided(now)
        with self.connect() as db:
            dbx.lock_writes(db,"POST")
            count=services.take_back(db,gone,now)
            if count: db.execute("INSERT INTO audit(at,admin,admin_name,action,target,detail) VALUES(?,NULL,'Google Play','refund','orders',?)",(now,"%d purchases taken back" % count))
        self.refunds_checked=now
        return count
    def _identity(self,db,token,now):
        row=db.execute("SELECT player FROM sessions WHERE token=? AND expires>?",(token_hash(token),now)).fetchone()
        if not row: fail(401,"Sign in required")
        services.touch(db,row["player"],now)
        return row["player"]
    def who(self,token):
        """Player of a session, or None. Used by the live connection, which has no request to answer."""
        with self.connect() as db:
            row=db.execute("SELECT s.player FROM sessions s JOIN players p ON p.id=s.player WHERE s.token=? AND s.expires>? AND p.banned=0 AND p.deleted=0",(token_hash(token),int(time.time()))).fetchone()
            if not row or services.config(db)["maintenance"]: return None
            return row["player"]
    def settle_arena(self,result,now=None):
        """Called once per finished arena, outside of any request."""
        with self.connect() as db:
            dbx.lock_writes(db,"POST")
            community.arena_done(db,result,int(time.time()) if now is None else now)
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
        for side in ("a","b"):
            player=db.execute("SELECT name,look FROM players WHERE id=?",(row[side],)).fetchone() if row[side] else None
            result["name_"+side]=player["name"] if player else ""
            result["look_"+side]=store.look(player["look"]) if player else {}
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
                db.execute("INSERT INTO season_stats(season,player,rating,wins,losses,draws) VALUES(?,?,?,?,?,?) ON CONFLICT(season,player) DO UPDATE SET rating=excluded.rating,wins=season_stats.wins+excluded.wins,losses=season_stats.losses+excluded.losses,draws=season_stats.draws+excluded.draws",(season,pid,rating,int(winner==pid),int(winner is not None and winner!=pid),int(winner is None)))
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
        taken={r[0] for r in db.execute("SELECT tier FROM week_claims WHERE kind='boss' AND week=? AND player=?",(week,pid))}
        return {"week":week,"region":week%5,"max_hp":WORLD_BOSS_HP,"damage":total,"percent":percent,"defeated":total>=WORLD_BOSS_HP,
            "tiers":[percent>=t for t in WORLD_BOSS_TIERS],"eligible_tiers":[participated and percent>=t for t in WORLD_BOSS_TIERS],
            "tier_percent":list(WORLD_BOSS_TIERS),"tier_rewards":list(community.BOSS_REWARDS),"claimed_tiers":[i in taken for i in range(3)],
            "my_damage":mine[0],"my_hits":mine[1],"hits_left_today":max(0,WORLD_BOSS_DAILY_HITS-today),"hit_cap":WORLD_BOSS_HIT_CAP,
            "top_players":[dict(x) for x in players],"top_guilds":[dict(x) for x in guilds]}
    def _world_boss(self,db,method,path,body,pid,now):
        if method=="GET" and path=="/worldboss": return self._world_boss_view(db,pid,now)
        if method=="POST" and path=="/worldboss/claim":
            return community.boss_claim(db,self._world_boss_view(db,pid,now),pid,body.get("tier"),now)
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
    def _lobby_code(self,db):
        while True:
            code="".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ23456789") for _ in range(5))
            if not db.execute("SELECT 1 FROM lobbies WHERE code=?",(code,)).fetchone(): return code
    def _lobby_view(self,db,pid,now):
        lobby=self._lobby(db,pid,now)
        invites=db.execute("SELECT l.id,p.name,l.expires FROM lobby_invites i JOIN lobbies l ON l.id=i.lobby JOIN players p ON p.id=l.owner WHERE i.player=? AND i.expires>? AND l.expires>? ORDER BY l.id LIMIT 30",(pid,now,now)).fetchall()
        if not lobby: return {"lobby":None,"invites":[dict(x) for x in invites],"arena_active":self.arena.active(pid)}
        members=db.execute("SELECT p.id,p.name,p.look,m.ready FROM lobby_members m JOIN players p ON p.id=m.player WHERE m.lobby=? ORDER BY CASE WHEN p.id=? THEN 0 ELSE 1 END,p.name",(lobby["id"],lobby["owner"])).fetchall()
        return {"lobby":dict(lobby,you=pid,members=[dict(x,look=store.look(x["look"])) for x in members]),"invites":[dict(x) for x in invites],"arena_active":self.arena.active(pid)}
    def _clear_lobbies(self,db,now):
        db.execute("DELETE FROM lobby_invites WHERE expires<=?",(now,))
        db.execute("DELETE FROM lobbies WHERE expires<=?",(now,))
    def _social(self,db,method,path,body,pid,now):
        if method=="GET" and path=="/friends":
            rows=db.execute("SELECT p.id,p.name,p.look,f.sender,f.accepted FROM friends f JOIN players p ON p.id=CASE WHEN f.lo=? THEN f.hi ELSE f.lo END WHERE f.lo=? OR f.hi=? ORDER BY p.name",(pid,pid,pid)).fetchall()
            return {"friends":[{"id":r["id"],"name":r["name"],"look":store.look(r["look"]),"state":"accepted" if r["accepted"] else "outgoing" if r["sender"]==pid else "incoming"} for r in rows]}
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
                if community.blocked(db,pid,target): fail(403,"Not possible with this player")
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
                if self.arena.searching(pid): fail(409,"Stop searching first")
                lid=db.execute("INSERT INTO lobbies(owner,expires,code) VALUES(?,?,?)",(pid,now+1800,self._lobby_code(db))).lastrowid
                db.execute("INSERT INTO lobby_members(player,lobby) VALUES(?,?)",(pid,lid))
            elif path=="/lobby/code":
                # Whoever got the code from the host may come in, also without being friends.
                if lobby: fail(409,"Already in a lobby")
                if self.arena.searching(pid): fail(409,"Stop searching first")
                key="lobby:%d" % pid
                admin_api.check_lock(db,key,now)
                code=re.sub(r"[^A-Z0-9]","",str(body.get("code",""))[:20].upper())
                found=db.execute("SELECT id FROM lobbies WHERE code=? AND code!='' AND expires>?",(code,now)).fetchone()
                if not found or any(community.blocked(db,pid,m[0]) for m in db.execute("SELECT player FROM lobby_members WHERE lobby=?",(found["id"],)).fetchall()):
                    admin_api.record_failure(db,key,now,10,900)
                    raise admin_api._commit_then(404,"Lobby not found")
                admin_api.clear_failures(db,key)
                lid=found["id"]
                if db.execute("SELECT COUNT(*) FROM lobby_members WHERE lobby=?",(lid,)).fetchone()[0]>=4: fail(409,"Lobby full")
                db.execute("INSERT INTO lobby_members(player,lobby) VALUES(?,?)",(pid,lid))
                db.execute("DELETE FROM lobby_invites WHERE lobby=? AND player=?",(lid,pid))
                db.execute("UPDATE lobby_members SET ready=0 WHERE lobby=?",(lid,))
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
                    members=db.execute("SELECT p.id,p.name,p.look,m.ready FROM lobby_members m JOIN players p ON p.id=m.player WHERE m.lobby=? ORDER BY p.id",(lid,)).fetchall()
                    if not 2<=len(members)<=4 or (mode=="tdm" and len(members)!=4) or not all(m["ready"] for m in members): fail(409,"Arena requires two to four ready players; TDM requires four")
                    db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                    if any(self._match(db,m["id"]) for m in members): fail(409,"Player already in matchmaking or a match")
                    try: self.arena.create([(m["id"],m["name"]) for m in members],mode,{m["id"]:store.look(m["look"]) for m in members},scene=self.arena.scene([m["id"] for m in members],body.get("map")))
                    except ArenaError as e: fail(409,str(e))
                    # The lobby stays: after the fight everybody is together again for the next one.
                    db.execute("UPDATE lobbies SET expires=? WHERE id=?",(now+1800,lid))
                    db.execute("UPDATE lobby_members SET ready=0 WHERE lobby=?",(lid,))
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
    def dispatch(self,method,path,body=None,token="",now=None,query=None,client=""):
        body={} if body is None else body
        if not isinstance(body,dict): fail(400,"Invalid request")
        now=int(time.time()) if now is None else now
        checked=self._ask_google(method,path,body,token,now)
        try: result=self._dispatch(method,path,body,token,now,query or {},client,checked)
        except sqlite3.OperationalError as error:
            # A read that also had to note something met another writer. Nothing was changed: again, waiting in line this time.
            if method!="GET" or "locked" not in str(error): raise
            result=self._dispatch(method,path,body,token,now,query or {},client,checked,True)
        if path=="/shop/google/verify":
            # Google gives the money back after three days without this. The app asks again until it worked.
            try: result["confirmed"]=google_api.acknowledge(checked,now)
            except APIError: result["confirmed"]=False
        return result
    def _dispatch(self,method,path,body,token,now,query,client,checked,in_line=False):
        with self.connect() as db:
            dbx.lock_writes(db,"POST" if in_line else method)
            if method=="GET" and path=="/health":
                db.execute("SELECT 1").fetchone()
                if self.arena.silent()>CLOCK_GONE: fail(503,"The arena clock has stopped")
                return {"status":"ok","protocol":4}
            if path.startswith("/admin/api/"): return admin_api.dispatch(self,db,method,path,body,token,now,query)
            if method=="GET" and path=="/config": return dict(services.public_config(db,now),live_arena=self.realtime)
            if method=="GET" and path=="/site":
                tops={board:community.board_top(db,board,now,5) for board in ("endless_day","score_week")}
                return dict(services.site_info(db,now,self.realtime),tops=tops)
            if method=="GET" and path=="/version.json": return services.version_info(db)
            if services.config(db)["maintenance"]: fail(503,"Maintenance, please try again later")
            if method=="GET" and path=="/ranked":
                season=season_id(now)
                rows=db.execute("SELECT p.id,p.name,s.rating,s.wins,s.losses,s.draws FROM season_stats s JOIN players p ON p.id=s.player WHERE s.season=? AND p.banned=0 AND p.deleted=0 ORDER BY s.rating DESC,s.wins DESC,p.id LIMIT 50",(season,)).fetchall()
                return {"season":season,"ranked":[dict(x,league=league(x["rating"])) for x in rows]}
            if method=="GET" and path=="/leaderboards":
                players=db.execute("SELECT id,name,wins,losses FROM players WHERE wins+losses>0 AND banned=0 AND deleted=0 ORDER BY wins DESC,losses ASC,id LIMIT 50").fetchall()
                guilds=db.execute("SELECT g.id,g.name,COUNT(m.player) members,COALESCE(SUM(p.wins),0) wins FROM guilds g JOIN members m ON m.guild=g.id JOIN players p ON p.id=m.player GROUP BY g.id,g.name ORDER BY wins DESC,g.id LIMIT 50").fetchall()
                return {"players":[public_player(x) for x in players],"guilds":[dict(x) for x in guilds]}
            if method=="POST" and path in ("/register","/login","/recover","/auth/google","/auth/device/start","/auth/device/poll"):
                return self._enter(db,path,body,now,client,checked)
            pid=self._identity(db,token,now)
            if method=="POST" and path=="/auth/device/approve":
                code=re.sub(r"[^A-Z0-9]+","-",str(body.get("code",""))[:20].strip().upper())
                if db.execute("UPDATE device_codes SET player=? WHERE code=? AND player IS NULL AND expires>?",(pid,code,now)).rowcount!=1:
                    admin_api.check_lock(db,"device:%d" % pid,now)
                    admin_api.record_failure(db,"device:%d" % pid,now,10,900)
                    raise admin_api._commit_then(404,"Code not found or expired")
                return {"ok":True}
            if method=="POST" and path=="/voucher/redeem":
                key="voucher:%d" % pid
                admin_api.check_lock(db,key,now)
                try: result=store.redeem(db,pid,body.get("code"),now)
                except APIError as error:
                    # Guessing codes is limited; the failed attempt is counted.
                    if error.status not in (400,404): raise
                    admin_api.record_failure(db,key,now,8,900)
                    raise admin_api._commit_then(error.status,error.message) from None
                admin_api.clear_failures(db,key)
                return result
            result=services.dispatch(self,db,method,path,body,pid,now,token_hash(token),query,checked)
            if result is not None: return result
            if (path.startswith("/arena/") or path=="/lobby/arena") and not self.realtime:
                fail(503,"Live arenas need the dedicated server")
            if path.startswith("/arena/"):
                try:
                    if method=="GET" and path=="/arena/current": return self.arena.snapshot(pid)
                    if method=="POST" and path=="/arena/input": return self.arena.input(pid,body)
                    if method=="POST" and path=="/arena/leave": return self.arena.leave(pid)
                    if method=="GET" and path=="/arena/search": return dict(self.arena.search_view(pid),arena_active=self.arena.active(pid))
                    if method=="POST" and path=="/arena/search/stop": return self.arena.stop_search(pid)
                    if method=="POST" and path in ("/arena/search","/arena/solo"):
                        if self._lobby(db,pid,now): fail(409,"Leave the lobby first")
                        db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                        if self._match(db,pid): fail(409,"Player already in matchmaking or a match")
                        row=db.execute("SELECT name,look FROM players WHERE id=?",(pid,)).fetchone()
                        if path=="/arena/solo":
                            self.arena.create([(pid,row["name"])],"coop",{pid:store.look(row["look"])},"solo",scene=self.arena.scene([pid],body.get("map")))
                            return self.arena.snapshot(pid)
                        blocks=[x[0] for x in db.execute("SELECT blocked FROM blocks WHERE player=? UNION SELECT player FROM blocks WHERE blocked=?",(pid,pid)).fetchall()]
                        return dict(self.arena.search(pid,row["name"],body.get("mode"),store.look(row["look"]),blocks),arena_active=False)
                except ArenaError as e: fail(409,str(e))
                fail(404,"Unknown arena endpoint")
            if path.startswith(("/friends","/lobby/")):
                return self._social(db,method,path,body,pid,now)
            if path in ("/worldboss","/worldboss/hit","/worldboss/claim"):
                return self._world_boss(db,method,path,body,pid,now)
            if method=="GET" and path=="/me":
                row=db.execute("SELECT * FROM players WHERE id=?",(pid,)).fetchone()
                guild=self._member(db,pid)
                return {"player":public_player(row),"guild":dict(guild) if guild else None,"season":season_id(now),"rank":self._rank(db,pid,season_id(now)),"inbox":store.inbox_count(db,pid,now),"owned":services.owned(db,pid)}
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
                if RESERVED.match(name) or db.execute("SELECT id FROM guilds WHERE name=?",(name,)).fetchone(): fail(409,"Guild name unavailable")
                gid=db.execute("INSERT INTO guilds(name,owner) VALUES(?,?)",(name,pid)).lastrowid
                db.execute("INSERT INTO members(player,guild) VALUES(?,?)",(pid,gid))
                db.execute("DELETE FROM guild_requests WHERE player=?",(pid,))
                return {"ok":True,"guild_id":gid}
            if method=="POST" and path=="/guild/join":
                gid=body.get("id")
                if type(gid) is not int or gid<1: fail(400,"Invalid guild ID")
                if self._member(db,pid): fail(409,"Already in a guild")
                wanted=db.execute("SELECT approval FROM guilds WHERE id=?",(gid,)).fetchone()
                if not wanted: fail(404,"Guild not found")
                if wanted["approval"]:
                    db.execute("INSERT INTO guild_requests VALUES(?,?,?) ON CONFLICT(player) DO UPDATE SET guild=excluded.guild,at=excluded.at",(pid,gid,now))
                    return {"ok":True,"asked":True}
                community.join_guild(db,pid,gid)
                return {"ok":True,"asked":False}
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
                if self.arena.searching(pid): fail(409,"Stop searching first")
                db.execute("UPDATE matches SET status='cancelled' WHERE status='waiting' AND deadline<=?",(now,))
                existing=self._match(db,pid)
                if existing: return self._match_view(db,existing,pid)
                waiting=db.execute("SELECT * FROM matches WHERE status='waiting' AND a!=? AND NOT EXISTS(SELECT 1 FROM blocks x WHERE (x.player=a AND x.blocked=?) OR (x.player=? AND x.blocked=a)) ORDER BY id LIMIT 1",(pid,pid,pid)).fetchone()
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
    "/admin/app.js":("app.js","text/javascript; charset=utf-8"),"/admin/business.js":("business.js","text/javascript; charset=utf-8"),"/admin/stats.js":("stats.js","text/javascript; charset=utf-8"),"/admin/style.css":("style.css","text/css; charset=utf-8")}
ADMIN_CSP="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
SITE_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),"site")
SITE_TYPES={".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8",
    ".webp":"image/webp",".png":"image/png",".jpg":"image/jpeg",".txt":"text/plain; charset=utf-8",".woff2":"font/woff2"}
SITE_PAGES={"/":"index.html","/konto":"konto.html","/impressum":"text.html","/datenschutz":"text.html","/regeln":"text.html"}
def site_files():
    """Fixed list made at start: a request can only ever name one of these files."""
    files={}
    for folder,_folders,names in os.walk(SITE_DIR):
        for name in names:
            path=os.path.join(folder,name)
            if os.path.splitext(name)[1] in SITE_TYPES and not name.endswith(".html"): files["/"+os.path.relpath(path,SITE_DIR).replace(os.sep,"/")]=path
    files.update({url:os.path.join(SITE_DIR,name) for url,name in SITE_PAGES.items() if os.path.exists(os.path.join(SITE_DIR,name))})
    return files
SITE_FILES=site_files()
def site_csp():
    google=" https://accounts.google.com" if google_api.client_id() else ""
    return ("default-src 'none'; script-src 'self'%s; style-src 'self'%s; img-src 'self' data:; connect-src 'self'%s; frame-src%s; "
        "font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'") % (google,google,google,google or " 'none'")
def body_limit(path):
    return 262144 if path=="/save" else 65536 if path=="/admin/api/config" else 16384
def local_client(address):
    return address in gate.LOCAL
JSON_HEADERS=[("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),("Referrer-Policy","no-referrer")]

def respond(game,method,raw_path,header,read_body,client_ip,origins,admin_remote):
    """One request, independent of the web server: returns (status, [(header, value)], body bytes).
    header(name) gives a request header or None; read_body(length) gives the raw body."""
    parts=urlsplit(raw_path)
    path=parts.path
    origin=header("Origin")
    def answer(status,payload):
        data=json.dumps(payload).encode()
        headers=[("Content-Type","application/json")]+JSON_HEADERS+[("Vary","Origin")]
        if origin and origin in origins and not path.startswith("/admin"): headers.append(("Access-Control-Allow-Origin",origin))
        return status,headers,data
    if method=="OPTIONS":
        if origin not in origins or path.startswith("/admin"): return answer(403,{"error":"Origin not allowed"})
        return 204,[("Access-Control-Allow-Origin",origin),("Access-Control-Allow-Methods","GET, POST, OPTIONS"),
            ("Access-Control-Allow-Headers","Authorization, Content-Type"),("Vary","Origin")],b""
    if method not in ("GET","POST"): return answer(405,{"error":"Method not allowed"})
    try:
        if path.startswith("/admin"):
            # The dashboard answers only on this machine unless admin_remote is set (then only behind TLS).
            if not admin_remote and not local_client(client_ip): fail(404,"Unknown endpoint")
            host=str(header("Host") or "")
            if origin and origin not in ("http://"+host,"https://"+host): fail(403,"Origin not allowed")
            if method=="GET" and path in ADMIN_FILES:
                name,content_type=ADMIN_FILES[path]
                with open(os.path.join(ADMIN_DIR,name),"rb") as f: data=f.read()
                return 200,[("Content-Type",content_type)]+JSON_HEADERS+[("Content-Security-Policy",ADMIN_CSP),("X-Frame-Options","DENY")],data
        else:
            host=str(header("Host") or "")
            if origin and origin not in origins and origin not in ("http://"+host,"https://"+host): fail(403,"Origin not allowed")
            if method=="GET" and path in SITE_FILES:
                name=SITE_FILES[path]
                with open(name,"rb") as f: data=f.read()
                kind=SITE_TYPES[os.path.splitext(name)[1]]
                headers=[("Content-Type",kind),("X-Content-Type-Options","nosniff"),("Referrer-Policy","no-referrer"),("Cache-Control","public, max-age=86400" if path.startswith(("/img/","/fonts/")) else "no-cache")]
                if kind.startswith("text/html"): headers+=[("Content-Security-Policy",site_csp()),("X-Frame-Options","DENY")]
                return 200,headers,data
        body={}
        if method=="POST":
            length=int(header("Content-Length") or "0")
            if not 0<=length<=body_limit(path): fail(413,"Request too large")
            body=json.loads(read_body(length) or b"{}")
        auth=str(header("Authorization") or "")
        token=auth[7:] if auth.startswith("Bearer ") else ""
        return answer(200,game.dispatch(method,path,body,token,query=parse_qs(parts.query),client="" if local_client(client_ip) else client_ip))
    except APIError as e: return answer(e.status,dict(getattr(e,"extra",{}),error=e.message))
    except (ValueError,UnicodeError,OverflowError): return answer(400,{"error":"Invalid request"})
    except dbx.errors(): return answer(503,{"error":"Database unavailable"})

AT_ONCE=48              # requests worked on at the same time; more only wait for each other and for the database
CLOCK_GONE=5            # seconds without a step: something is badly wrong
STOP_SECONDS=250        # the longest fight (co-op) takes 240 seconds

def serve(path,host,port,origins,test_payments=False,admin_remote=False,behind_proxy=False,stop_seconds=STOP_SECONDS,ready=None,handover=False):
    """The permanently running server. ready(web, close_down) is called once it answers (tests).
    handover: a newer copy may take over while this one still runs (see Game.take_over)."""
    game=Game(path,test_payments)
    entrance=gate.Gate()
    places=threading.BoundedSemaphore(AT_ONCE)
    warned=[]
    copy=secrets.token_hex(8)
    charge=threading.Lock()
    mine={"taken":not handover,"over":False}
    def take_charge():
        """The first visitor from outside proves that this copy gets the visitors now. The host's own tests do not count."""
        with charge:
            if mine["taken"]: return
            try:
                game.take_over(copy)
                mine["taken"]=True
            except dbx.errors(): pass       # the next visitor tries again
    class Handler(BaseHTTPRequestHandler):
        server_version="DestroyEverything"
        sys_version=""
        timeout=30          # somebody who never finishes a request does not keep a thread for ever
        def log_message(self,format,*args):
            pass
        def _handle(self):
            who=gate.visitor(self.client_address[0],self.headers,behind_proxy)
            if who=="unknown" and not behind_proxy and not warned:
                warned.append(1)
                print("Requests come through a proxy. Start the server with --behind-proxy, otherwise all visitors count as one.",flush=True)
            if who=="unknown" and behind_proxy and urlsplit(self.path).path!="/health" and self.command!="HEAD": game.nameless+=1
            if not mine["taken"] and who!="unknown" and urlsplit(self.path).path!="/health": take_charge()
            wait=entrance.wait(who,urlsplit(self.path).path)
            if wait: status,headers,data=429,[("Content-Type","application/json"),("Retry-After",str(wait))]+JSON_HEADERS,json.dumps({"error":"Too many attempts, try again in %d s" % wait}).encode()
            elif self.command=="GET" and live.wants_live(self): return live.serve(self,game,origins,"" if local_client(who) else gate.group(who))
            else: status,headers,data=self._answer(who)
            self.send_response(status)
            for name,value in headers: self.send_header(name,value)
            self.send_header("Content-Length",str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def _answer(self,who):
            sorry=lambda status,text: (status,[("Content-Type","application/json")]+JSON_HEADERS,json.dumps({"error":text}).encode())
            if not places.acquire(timeout=10): return sorry(503,"Server busy, please try again")
            try: return respond(game,self.command,self.path,self.headers.get,self.rfile.read,who,origins,admin_remote)
            except OSError: raise
            except Exception:
                traceback.print_exc()
                return sorry(500,"Server error")
            finally: places.release()
        def _quiet(self):
            # A phone that went away in the middle is no news for the log.
            try: self._handle()
            except OSError: self.close_connection=True
        do_GET=do_POST=do_OPTIONS=_quiet
        def do_HEAD(self):
            """Hosts ask like this whether somebody is there."""
            self.send_response(200)
            self.send_header("Content-Length","0")
            self.end_headers()
    stop=threading.Event()
    leaving=threading.Event()
    def settle(result):
        try: game.settle_arena(result)
        except dbx.errors() as error: print("Arena %d could not be stored: %s" % (result["id"],type(error).__name__),flush=True)
    worker=threading.Thread(target=game.arena.run,args=(stop,settle),daemon=True)
    class Web(ThreadingHTTPServer):
        request_queue_size=256      # many phones at once; the default of 5 turns the sixth away
    web=Web((host,port),Handler)
    web.daemon_threads=True
    def close_down(*_):
        """First signal: no new arenas, running fights may end. Second signal: stop now."""
        if leaving.is_set(): return stop.set()
        leaving.set()
        game.arena.close()
        def wait():
            print("Stopping: %d fights still running" % game.arena.running(),flush=True)
            end=time.monotonic()+stop_seconds
            while game.arena.running() and time.monotonic()<end and not stop.is_set(): time.sleep(0.1)
            time.sleep(0.3)     # the last picture with the result is on its way
            web.shutdown()
        threading.Thread(target=wait,daemon=True).start()
    def watch():
        while not stop.wait(2 if handover else 5):
            if handover and mine["taken"]:
                try:
                    if not mine["over"] and not game.in_charge(copy):
                        mine["over"]=True
                        game.arena.close()
                        print("A newer copy has taken over: %d fights still running here" % game.arena.running(),flush=True)
                except dbx.errors(): pass
                if mine["over"]: game.arena.send_over()
            if game.arena.silent()>30:
                print("The arena clock has stopped, ending the server so that it is started again",flush=True)
                os._exit(3)
    def refunds():
        wait=60
        while not stop.wait(wait):
            wait=3600
            if not google_api.play_ready() or mine["over"]: continue
            try:
                count=game.check_refunds()
                if count: print("Google took back %d purchases" % count,flush=True)
            except APIError as error: print("Refunds could not be checked: %s" % error.message,flush=True)
            except dbx.errors() as error: print("Refunds could not be checked: %s" % type(error).__name__,flush=True)
    if threading.current_thread() is threading.main_thread():
        for name in ("SIGTERM","SIGINT"): signal.signal(getattr(signal,name),close_down)
    worker.start()
    threading.Thread(target=watch,daemon=True).start()
    threading.Thread(target=refunds,daemon=True).start()
    if ready: ready(web,close_down)
    try: web.serve_forever()
    finally:
        stop.set()
        worker.join(timeout=12)     # results that are not stored yet
        web.server_close()
        print("Stopped",flush=True)

def forget_again(game,older):
    """After a backup was put back: whoever deleted their account since then stays deleted.
    older: the database that was in use until now."""
    with dbx.connect(older) as db:
        gone=[(r["id"],r["created"]) for r in db.execute("SELECT id,created FROM players WHERE deleted=1").fetchall()]
    count=0
    with game.connect() as db:
        dbx.lock_writes(db,"POST")
        for pid,created in gone:
            if db.execute("SELECT 1 FROM players WHERE id=? AND created=? AND deleted=0",(pid,created)).fetchone():
                services.anonymize(db,pid,int(time.time()))
                count+=1
    return count

def wsgi_app(game,origins,admin_remote):
    """WSGI entry (used on Vercel): same answers as the built-in server, but without live arenas."""
    def app(environ,start_response):
        def header(name):
            key=name.upper().replace("-","_")
            if key in ("CONTENT_LENGTH","CONTENT_TYPE"): return environ.get(key)
            return environ.get("HTTP_"+key)
        raw_path=environ.get("PATH_INFO","/")
        if environ.get("QUERY_STRING"): raw_path+="?"+environ["QUERY_STRING"]
        status,headers,data=respond(game,environ.get("REQUEST_METHOD","GET"),raw_path,header,environ["wsgi.input"].read,
            header("X-Real-Ip") or environ.get("REMOTE_ADDR",""),origins,admin_remote)
        reasons={200:"OK",204:"No Content",400:"Bad Request",401:"Unauthorized",402:"Payment Required",403:"Forbidden",404:"Not Found",405:"Method Not Allowed",409:"Conflict",410:"Gone",413:"Payload Too Large",429:"Too Many Requests",501:"Not Implemented",503:"Service Unavailable"}
        start_response("%d %s" % (status,reasons.get(status,"Error")),headers+[("Content-Length",str(len(data)))])
        return [data]
    return app

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Destroy Everything server (local test server, admin dashboard at /admin)")
    parser.add_argument("--db",default=os.getenv("DESTROY_DB","destroy-online.sqlite3"))
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8080)
    parser.add_argument("--test-payments",action="store_true",help="allow test orders without real money (never on a public server)")
    parser.add_argument("--admin-remote",action="store_true",default=os.getenv("DESTROY_ADMIN_REMOTE","")=="1",help="answer /admin from other machines too (only behind TLS)")
    parser.add_argument("--behind-proxy",action="store_true",default=os.getenv("DESTROY_BEHIND_PROXY","")=="1",help="visitors come through a TLS front (Caddy, nginx) that notes their address in X-Forwarded-For")
    parser.add_argument("--forget-from",metavar="DB",help="after restoring a backup: delete the accounts again that are deleted in DB, then exit")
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
        where="your server's /admin" if dbx.is_postgres(args.db) else "http://127.0.0.1:%d/admin" % args.port
        print("Admin %s (%s) created. Dashboard: %s" % (args.create_admin,args.role,where))
        sys.exit(0)
    if args.forget_from:
        print("Accounts deleted again: %d" % forget_again(Game(args.db),args.forget_from))
        sys.exit(0)
    print("Destroy Everything server on http://%s:%d  (dashboard: /admin, test payments: %s)" % (args.host,args.port,"on" if args.test_payments else "off"),flush=True)
    on_render=os.getenv("DESTROY_BEHIND_PROXY","")==gate.RENDER
    serve(args.db,args.host,args.port,{x for x in os.getenv("DESTROY_ORIGINS","").split(",") if x},args.test_payments,args.admin_remote,gate.RENDER if on_render else args.behind_proxy,handover=on_render)
