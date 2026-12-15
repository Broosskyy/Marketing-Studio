"""Destroy Everything independent online prototype. Python 3.11+, SQLite, no dependencies."""
import argparse
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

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
"""
class APIError(Exception):
    def __init__(self,status,message):
        self.status,self.message=status,message
def fail(status,message):
    raise APIError(status,message)
def password_hash(password,salt=None):
    salt=secrets.token_hex(16) if salt is None else salt
    return salt+":"+hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()
def public_player(row):
    return {"id":row["id"],"name":row["name"],"wins":row["wins"],"losses":row["losses"],"points":row["wins"]*3}
def season_id(now):
    return time.strftime("%Y-%m",time.gmtime(now))
def league(rating):
    return next(name for threshold,name in [(2400,"Legend"),(2100,"Champion"),(1800,"Master"),(1550,"Diamond"),(1350,"Platinum"),(1150,"Gold"),(1000,"Silver"),(0,"Bronze")] if rating>=threshold)
class Game:
    def __init__(self,path):
        self.path=path
        with self.connect() as db:
            db.executescript(SCHEMA)
            if 'season' not in {r[1] for r in db.execute('PRAGMA table_info(matches)')}:
                db.execute("ALTER TABLE matches ADD COLUMN season TEXT")
            if 'officer' not in {r[1] for r in db.execute('PRAGMA table_info(members)')}:
                db.execute('ALTER TABLE members ADD COLUMN officer INTEGER NOT NULL DEFAULT 0')
    def connect(self):
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db
    def _session(self,db,pid,now):
        token=secrets.token_urlsafe(32)
        db.execute("DELETE FROM sessions WHERE expires<=?",(now,))
        db.execute("INSERT INTO sessions VALUES(?,?,?)",(token_hash(token),pid,now+86400))
        return {"token":token,"expires":now+86400}
    def _identity(self,db,token,now):
        row=db.execute("SELECT player FROM sessions WHERE token=? AND expires>?",(token_hash(token),now)).fetchone()
        if not row: fail(401,"Sign in required")
        return row["player"]
    def _match(self,db,pid):
        return db.execute("SELECT * FROM matches WHERE (a=? OR b=?) AND status IN ('waiting','active') ORDER BY id DESC LIMIT 1",(pid,pid)).fetchone()
    def _latest(self,db,pid):
        return self._match(db,pid) or db.execute("SELECT * FROM matches WHERE a=? OR b=? ORDER BY id DESC LIMIT 1",(pid,pid)).fetchone()
    def _match_view(self,db,row,pid):
        if not row: return {"match":None}
        result={key:row[key] for key in ("id","status","turn","next","hp_a","hp_b","charge_a","charge_b","guard_a","guard_b","deadline","winner","last")}
        result["season"]=row["season"]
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
    def _member(self,db,pid):
        return db.execute("SELECT g.id,g.name,g.owner,CASE WHEN g.owner=m.player THEN 'leader' WHEN m.officer=1 THEN 'officer' ELSE 'member' END role FROM guilds g JOIN members m ON g.id=m.guild WHERE m.player=?",(pid,)).fetchone()
    def dispatch(self,method,path,body=None,token="",now=None):
        body={} if body is None else body
        if not isinstance(body,dict): fail(400,"Invalid request")
        now=int(time.time()) if now is None else now
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE" if method=="POST" else "BEGIN")
            if method=="GET" and path=="/health": return {"status":"ok","protocol":1}
            if method=="GET" and path=="/ranked":
                season=season_id(now)
                rows=db.execute("SELECT p.id,p.name,s.rating,s.wins,s.losses,s.draws FROM season_stats s JOIN players p ON p.id=s.player WHERE s.season=? ORDER BY s.rating DESC,s.wins DESC,p.id LIMIT 50",(season,)).fetchall()
                return {"season":season,"ranked":[dict(x,league=league(x["rating"])) for x in rows]}
            if method=="GET" and path=="/leaderboards":
                players=db.execute("SELECT id,name,wins,losses FROM players WHERE wins+losses>0 ORDER BY wins DESC,losses ASC,id LIMIT 50").fetchall()
                guilds=db.execute("SELECT g.id,g.name,COUNT(m.player) members,COALESCE(SUM(p.wins),0) wins FROM guilds g JOIN members m ON m.guild=g.id JOIN players p ON p.id=m.player GROUP BY g.id ORDER BY wins DESC,g.id LIMIT 50").fetchall()
                return {"players":[public_player(x) for x in players],"guilds":[dict(x) for x in guilds]}
            if method=="POST" and path in ("/register","/login"):
                name,password=body.get("name"),body.get("password")
                if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_]{3,20}",name) or not isinstance(password,str) or not 10<=len(password)<=128:
                    fail(400,"Name: 3-20 letters/numbers/underscore; password: 10-128 characters")
                row=db.execute("SELECT * FROM players WHERE name=?",(name,)).fetchone()
                if path=="/register":
                    if row: fail(409,"Name unavailable")
                    pid=db.execute("INSERT INTO players(name,password) VALUES(?,?)",(name,password_hash(password))).lastrowid
                else:
                    if not row: 
                        password_hash(password,"0"*32)
                        fail(401,"Invalid credentials")
                    if not hmac.compare_digest(row["password"],password_hash(password,row["password"].split(":")[0])): fail(401,"Invalid credentials")
                    pid=row["id"]
                return self._session(db,pid,now)
            pid=self._identity(db,token,now)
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
                if not row or body.get("id")!=row["id"]: fail(404,"Active match not found")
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
def serve(path,host,port,origins):
    game=Game(path)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,format,*args):
            pass
        def _send(self,status,body):
            encoded=json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            origin=self.headers.get("Origin")
            if origin in origins: self.send_header("Access-Control-Allow-Origin",origin)
            self.send_header("Vary","Origin")
            self.send_header("Content-Length",str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
        def do_OPTIONS(self):
            if self.headers.get("Origin") not in origins: return self._send(403,{"error":"Origin not allowed"})
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin",self.headers["Origin"])
            self.send_header("Access-Control-Allow-Methods","GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers","Authorization, Content-Type")
            self.send_header("Vary","Origin")
            self.end_headers()
        def _handle(self):
            try:
                origin=self.headers.get("Origin")
                if origin and origin not in origins: fail(403,"Origin not allowed")
                path=urlsplit(self.path).path
                body={}
                if self.command=="POST":
                    length=int(self.headers.get("Content-Length","0"))
                    if not 0<=length<=8192: fail(413,"Request too large")
                    body=json.loads(self.rfile.read(length) or b"{}")
                auth=self.headers.get("Authorization","")
                token=auth[7:] if auth.startswith("Bearer ") else ""
                self._send(200,game.dispatch(self.command,path,body,token))
            except APIError as e: self._send(e.status,{"error":e.message})
            except (ValueError,UnicodeError): self._send(400,{"error":"Invalid request"})
            except sqlite3.Error: self._send(503,{"error":"Database unavailable"})
        do_GET=do_POST=_handle
    ThreadingHTTPServer((host,port),Handler).serve_forever()
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--db",default=os.getenv("DESTROY_DB","destroy-online.sqlite3"))
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8080)
    args=parser.parse_args()
    serve(args.db,args.host,args.port,{x for x in os.getenv("DESTROY_ORIGINS","").split(",") if x})
