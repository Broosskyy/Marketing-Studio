"""Admin API for the dashboard (online/admin/). Separate admin accounts with roles,
every change is written to the audit log. By default the server only answers admin
requests from the same machine (127.0.0.1 / ::1).

Roles: support  read everything, suspend/unsuspend, sign players out, rename
       admin    + items, refunds, cloud save restore, password reset, delete,
                  guild moderation, world boss moderation, settings and news
       owner    + manage admin accounts
"""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import struct
import time
import services
from common import fail,password_hash,password_ok,token_hash,valid_password,day_of

SCHEMA = """
CREATE TABLE IF NOT EXISTS admins(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE, password TEXT NOT NULL,
 role TEXT NOT NULL, created INTEGER NOT NULL, disabled INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS admin_sessions(
 token TEXT PRIMARY KEY, admin INTEGER NOT NULL REFERENCES admins(id), expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS audit(
 id INTEGER PRIMARY KEY, at INTEGER NOT NULL, admin INTEGER, admin_name TEXT NOT NULL,
 action TEXT NOT NULL, target TEXT NOT NULL DEFAULT '', detail TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS audit_target ON audit(target,id);
CREATE TABLE IF NOT EXISTS login_failures(
 key TEXT PRIMARY KEY, count INTEGER NOT NULL, locked_until INTEGER NOT NULL);
"""
ROLES = ("support","admin","owner")
RANK = {role:i for i,role in enumerate(ROLES)}
SESSION_SECONDS = 8*3600
LOCK_FAILS = 5
LOCK_SECONDS = 300
PLAYER_LOCK_FAILS = 10
PLAYER_LOCK_SECONDS = 600
TOTP_STEP = 30

def migrate(db):
    import db as dbx
    db.executescript(dbx.schema(SCHEMA,getattr(db,"postgres",False)))
    dbx.add_column(db,"admins","totp_secret","TEXT NOT NULL DEFAULT ''")
    dbx.add_column(db,"admins","totp_pending","TEXT NOT NULL DEFAULT ''")
    dbx.add_column(db,"admins","totp_last","INTEGER NOT NULL DEFAULT 0")

def require_totp():
    return os.getenv("DESTROY_REQUIRE_TOTP","")=="1"

# ----- brute-force protection, stored in the database (works with several server instances) -----
def check_lock(db,key,now):
    row=db.execute("SELECT locked_until FROM login_failures WHERE key=?",(key,)).fetchone()
    if row and row[0]>now: fail(429,"Too many attempts, try again in %d s" % (row[0]-now))

def record_failure(db,key,now,limit,seconds):
    row=db.execute("SELECT count,locked_until FROM login_failures WHERE key=?",(key,)).fetchone()
    count=(row[0] if row and row[1]<=now else 0)+1
    locked=now+seconds if count>=limit else 0
    db.execute("INSERT INTO login_failures(key,count,locked_until) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET count=excluded.count,locked_until=excluded.locked_until",(key,0 if locked else count,locked))

def clear_failures(db,key):
    db.execute("DELETE FROM login_failures WHERE key=?",(key,))

# ----- two-factor codes (TOTP, RFC 6238), works with any authenticator app -----
def totp(secret,step):
    key=base64.b32decode(secret+"="*(-len(secret)%8))
    digest=hmac.new(key,struct.pack(">Q",step),hashlib.sha1).digest()
    offset=digest[-1]&15
    return "%06d" % ((struct.unpack(">I",digest[offset:offset+4])[0]&0x7fffffff)%1000000)

def totp_step_for(secret,code,now,last=0):
    """Matching time step (one step of clock drift allowed), never one used before."""
    if not isinstance(code,str) or not re.fullmatch(r"\d{6}",code.strip()): return 0
    current=int(now//TOTP_STEP)
    for step in (current-1,current,current+1):
        if step>last and hmac.compare_digest(totp(secret,step),code.strip()): return step
    return 0

def create_admin(db,name,password,role,now=None):
    now=int(time.time()) if now is None else now
    if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}",name): fail(400,"Admin name: 3-32 letters, numbers, _ . -")
    if not valid_password(password) or len(password)<12: fail(400,"Admin password: 12-128 characters")
    if role not in ROLES: fail(400,"Unknown role")
    if db.execute("SELECT id FROM admins WHERE name=?",(name,)).fetchone(): fail(409,"Admin name taken")
    return db.execute("INSERT INTO admins(name,password,role,created) VALUES(?,?,?,?)",(name,password_hash(password),role,now)).lastrowid

def audit(db,admin,action,target="",detail=""):
    db.execute("INSERT INTO audit(at,admin,admin_name,action,target,detail) VALUES(?,?,?,?,?,?)",
        (admin["now"],admin["id"],admin["name"],action,str(target),detail if isinstance(detail,str) else json.dumps(detail,ensure_ascii=False)))

def _need(admin,role):
    if RANK[admin["role"]]<RANK[role]: fail(403,"Role %s required" % role)

def _login(db,body,now):
    name,password=body.get("name"),body.get("password")
    if not isinstance(name,str) or not isinstance(password,str) or len(password)>128 or len(name)>40: fail(400,"Invalid request")
    key="admin:"+name.lower()
    check_lock(db,key,now)
    row=db.execute("SELECT * FROM admins WHERE name=?",(name,)).fetchone()
    good=bool(row) and not row["disabled"] and password_ok(row["password"],password)
    if not row: password_hash(password,"0"*32)
    if good and row["totp_secret"]:
        if not body.get("code"):
            raise _code_needed()
        step=totp_step_for(row["totp_secret"],body.get("code"),now,row["totp_last"])
        if not step: good=False
        else: db.execute("UPDATE admins SET totp_last=? WHERE id=?",(step,row["id"]))
    if not good:
        record_failure(db,key,now,LOCK_FAILS,LOCK_SECONDS)
        raise _commit_then(401,"Invalid credentials")
    clear_failures(db,key)
    token=secrets.token_urlsafe(32)
    db.execute("DELETE FROM admin_sessions WHERE expires<=?",(now,))
    db.execute("INSERT INTO admin_sessions VALUES(?,?,?)",(token_hash(token),row["id"],now+SESSION_SECONDS))
    audit(db,{"id":row["id"],"name":row["name"],"now":now},"login")
    return {"token":token,"expires":now+SESSION_SECONDS,"admin":{"id":row["id"],"name":row["name"],"role":row["role"],"totp":bool(row["totp_secret"])}}

def _code_needed():
    from common import APIError
    error=APIError(401,"Code required")
    error.extra={"code_required":True}
    return error

def _commit_then(status,message):
    """An error whose transaction is still committed (so failed attempts are counted)."""
    from common import APIError
    error=APIError(status,message)
    error.commit=True
    return error

def _identity(db,token,now):
    row=db.execute("SELECT a.* FROM admin_sessions s JOIN admins a ON a.id=s.admin WHERE s.token=? AND s.expires>? AND a.disabled=0",(token_hash(token),now)).fetchone()
    if not row: fail(401,"Admin sign-in required")
    return {"id":row["id"],"name":row["name"],"role":row["role"],"now":now,"totp":bool(row["totp_secret"])}

def _int(value,name="id"):
    if type(value) is str and value.isdigit(): value=int(value)
    if type(value) is not int or value<1: fail(400,"Invalid %s" % name)
    return value

def _player(db,pid):
    row=db.execute("SELECT * FROM players WHERE id=?",(pid,)).fetchone()
    if not row: fail(404,"Player not found")
    return row

def _series(db,sql,days,now):
    today=day_of(now)
    counts={r[0]:r[1] for r in db.execute(sql,(today-days+1,))}
    return [{"day":d,"date":time.strftime("%d.%m.",time.gmtime(d*86400)),"value":counts.get(d,0)} for d in range(today-days+1,today+1)]

def overview(db,now):
    today=day_of(now)
    one=lambda sql,*a: db.execute(sql,a).fetchone()[0]
    revenue=lambda provider: one("SELECT COALESCE(SUM(price_cents),0) FROM orders WHERE status='paid' AND provider=?",provider)
    from server import WORLD_BOSS_HP,world_boss_week
    boss=one("SELECT COALESCE(SUM(damage),0) FROM world_boss_hits WHERE week=?",world_boss_week(now))
    return {
        "players":one("SELECT COUNT(*) FROM players WHERE deleted=0"),
        "banned":one("SELECT COUNT(*) FROM players WHERE banned=1 AND deleted=0"),
        "deleted":one("SELECT COUNT(*) FROM players WHERE deleted=1"),
        "new_today":one("SELECT COUNT(*) FROM players WHERE created>=?",today*86400),
        "new_7d":one("SELECT COUNT(*) FROM players WHERE created>=?",(today-6)*86400),
        "dau":one("SELECT COUNT(*) FROM activity WHERE day=?",today),
        "wau":one("SELECT COUNT(DISTINCT player) FROM activity WHERE day>=?",today-6),
        "mau":one("SELECT COUNT(DISTINCT player) FROM activity WHERE day>=?",today-29),
        "sessions":one("SELECT COUNT(*) FROM sessions WHERE expires>?",now),
        "cloud_saves":one("SELECT COUNT(DISTINCT player) FROM saves"),
        "cloud_bytes":one("SELECT COALESCE(SUM(size),0) FROM saves"),
        "guilds":one("SELECT COUNT(*) FROM guilds"),
        "matches":one("SELECT COUNT(*) FROM matches WHERE status='done'"),
        "matches_active":one("SELECT COUNT(*) FROM matches WHERE status='active'"),
        "orders_paid":one("SELECT COUNT(*) FROM orders WHERE status='paid'"),
        "orders_refunded":one("SELECT COUNT(*) FROM orders WHERE status='refunded'"),
        "revenue_test_cents":revenue("test"),
        "revenue_real_cents":revenue("google"),
        "ads_today":one("SELECT COUNT(*) FROM ad_rewards WHERE day=?",today),
        "ads_7d":one("SELECT COUNT(*) FROM ad_rewards WHERE day>=?",today-6),
        "world_boss_percent":min(100,int(100*boss//WORLD_BOSS_HP)),
        "series_new":_series(db,"SELECT created/86400 d,COUNT(*) FROM players WHERE created/86400>=? AND created>0 GROUP BY d",14,now),
        "series_active":_series(db,"SELECT day,COUNT(*) FROM activity WHERE day>=? GROUP BY day",14,now),
        "series_ads":_series(db,"SELECT day,COUNT(*) FROM ad_rewards WHERE day>=? GROUP BY day",14,now),
        "settings":services.config(db),
    }

def player_detail(game,db,pid,now):
    row=_player(db,pid)
    from server import season_id,world_boss_week,public_player
    guild=db.execute("SELECT g.id,g.name,CASE WHEN g.owner=m.player THEN 'leader' WHEN m.officer=1 THEN 'officer' ELSE 'member' END role FROM members m JOIN guilds g ON g.id=m.guild WHERE m.player=?",(pid,)).fetchone()
    rows=lambda sql,*a: [dict(x) for x in db.execute(sql,a).fetchall()]
    return {"player":dict(public_player(row),created=row["created"],last_seen=row["last_seen"],banned=bool(row["banned"]),ban_reason=row["ban_reason"],deleted=bool(row["deleted"])),
        "guild":dict(guild) if guild else None,
        "rank":game._rank(db,pid,season_id(now)),
        "sessions":db.execute("SELECT COUNT(*) FROM sessions WHERE player=? AND expires>?",(pid,now)).fetchone()[0],
        "active_days_30":db.execute("SELECT COUNT(*) FROM activity WHERE player=? AND day>=?",(pid,day_of(now)-29)).fetchone()[0],
        "saves":rows("SELECT rev,created,size,device FROM saves WHERE player=? ORDER BY rev DESC",pid),
        "save_summary":_save_summary(db,pid),
        "orders":rows("SELECT id,product,price_cents,currency,provider,status,created,completed,refunded FROM orders WHERE player=? ORDER BY created DESC LIMIT 50",pid),
        "entitlements":rows("SELECT item,source,granted,revoked FROM entitlements WHERE player=? ORDER BY item",pid),
        "ads":rows("SELECT placement,day,created FROM ad_rewards WHERE player=? ORDER BY created DESC LIMIT 30",pid),
        "world_boss_damage":db.execute("SELECT COALESCE(SUM(damage),0) FROM world_boss_hits WHERE player=? AND week=?",(pid,world_boss_week(now))).fetchone()[0],
        "audit":rows("SELECT at,admin_name,action,detail FROM audit WHERE target=? ORDER BY id DESC LIMIT 30","player:%d" % pid),
        "items":services.ITEMS}

def _save_summary(db,pid):
    row=services.latest_save(db,pid)
    if not row: return None
    try: data=json.loads(row["data"])
    except ValueError: return None
    hero=data.get("hero") if isinstance(data.get("hero"),dict) else {}
    pick=lambda d,k: d.get(k) if isinstance(d.get(k),(int,float)) else None
    return {"rev":row["rev"],"coins":pick(data,"coins"),"eater_best":pick(data,"eater_best"),"eater_wins":pick(data,"eater_wins"),
        "stage":pick(data,"stage"),"hero_xp":pick(hero,"xp"),"language":data.get("language") if data.get("language") in ("de","en") else None}

def dispatch(game,db,method,path,body,token,now,query):
    if method=="POST" and path=="/admin/api/login": return _login(db,body,now)
    admin=_identity(db,token,now)
    q=lambda key,default="": (query.get(key) or [default])[0]
    if method=="GET" and path=="/admin/api/me": return {"admin":{k:admin[k] for k in ("id","name","role","totp")},"totp_required":require_totp()}
    if method=="POST" and path=="/admin/api/totp/setup":
        secret=base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")
        db.execute("UPDATE admins SET totp_pending=? WHERE id=?",(secret,admin["id"]))
        return {"secret":secret,"uri":"otpauth://totp/DestroyEverything:%s?secret=%s&issuer=DestroyEverything" % (admin["name"],secret)}
    if method=="POST" and path=="/admin/api/totp/enable":
        row=db.execute("SELECT totp_pending FROM admins WHERE id=?",(admin["id"],)).fetchone()
        step=totp_step_for(row[0],body.get("code"),now) if row and row[0] else 0
        if not step: fail(400,"Wrong code")
        db.execute("UPDATE admins SET totp_secret=totp_pending,totp_pending='',totp_last=? WHERE id=?",(step,admin["id"]))
        audit(db,admin,"totp_enable","admin:%d" % admin["id"])
        return {"ok":True}
    if method=="POST" and path=="/admin/api/totp/disable":
        if require_totp(): fail(409,"Two-factor sign-in is required on this server")
        row=db.execute("SELECT password FROM admins WHERE id=?",(admin["id"],)).fetchone()
        if not isinstance(body.get("password"),str) or not password_ok(row["password"],body["password"]): fail(401,"Invalid credentials")
        db.execute("UPDATE admins SET totp_secret='',totp_pending='',totp_last=0 WHERE id=?",(admin["id"],))
        audit(db,admin,"totp_disable","admin:%d" % admin["id"])
        return {"ok":True}
    if require_totp() and not admin["totp"] and path not in ("/admin/api/logout","/admin/api/password"):
        fail(403,"Two-factor sign-in required")
    if method=="POST" and path=="/admin/api/logout":
        db.execute("DELETE FROM admin_sessions WHERE token=?",(token_hash(token),))
        return {"ok":True}
    if method=="POST" and path=="/admin/api/password":
        row=db.execute("SELECT password FROM admins WHERE id=?",(admin["id"],)).fetchone()
        if not isinstance(body.get("old"),str) or not password_ok(row["password"],body["old"]): fail(401,"Invalid credentials")
        if not valid_password(body.get("new")) or len(body["new"])<12: fail(400,"Admin password: 12-128 characters")
        db.execute("UPDATE admins SET password=? WHERE id=?",(password_hash(body["new"]),admin["id"]))
        db.execute("DELETE FROM admin_sessions WHERE admin=? AND token<>?",(admin["id"],token_hash(token)))
        audit(db,admin,"password_change","admin:%d" % admin["id"])
        return {"ok":True}
    if method=="GET" and path=="/admin/api/overview": return overview(db,now)
    # ----- players -----
    if method=="GET" and path=="/admin/api/players":
        text=q("q").strip()[:40]
        page=max(0,int(q("page","0"))) if q("page","0").isdigit() else 0
        status=q("status","all")
        where,args=["1=1"],[]
        if text:
            if text.isdigit(): where.append("(p.id=? OR p.name LIKE ?)"); args+= [int(text),"%"+text+"%"]
            else: where.append("p.name LIKE ? ESCAPE '\\'"); args.append("%"+text.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")+"%")
        if status=="banned": where.append("p.banned=1")
        elif status=="deleted": where.append("p.deleted=1")
        elif status=="active": where.append("p.deleted=0 AND p.banned=0")
        sort={"new":"p.created DESC","seen":"p.last_seen DESC","wins":"p.wins DESC","name":"p.name"}.get(q("sort","seen"),"p.last_seen DESC")
        total=db.execute("SELECT COUNT(*) FROM players p WHERE "+" AND ".join(where),args).fetchone()[0]
        rows=db.execute("SELECT p.id,p.name,p.created,p.last_seen,p.wins,p.losses,p.banned,p.deleted,g.name guild,(SELECT COUNT(*) FROM entitlements e WHERE e.player=p.id AND e.revoked IS NULL) items,(SELECT MAX(rev) FROM saves s WHERE s.player=p.id) save_rev FROM players p LEFT JOIN members m ON m.player=p.id LEFT JOIN guilds g ON g.id=m.guild WHERE "+" AND ".join(where)+" ORDER BY "+sort+",p.id LIMIT 50 OFFSET ?",args+[page*50]).fetchall()
        return {"total":total,"page":page,"players":[dict(x) for x in rows]}
    if method=="GET" and path=="/admin/api/player": return player_detail(game,db,_int(q("id")),now)
    if method=="GET" and path=="/admin/api/player/export":
        pid=_int(q("id"))
        audit(db,admin,"export","player:%d" % pid)
        return services.export_player(db,pid)
    if method=="GET" and path=="/admin/api/player/save":
        pid,rev=_int(q("id")),_int(q("rev"),"revision")
        row=db.execute("SELECT data FROM saves WHERE player=? AND rev=?",(pid,rev)).fetchone()
        if not row: fail(404,"Save not found")
        return {"rev":rev,"data":json.loads(row[0])}
    if method=="POST" and path.startswith("/admin/api/player/"):
        action=path.rsplit("/",1)[1]
        pid=_int(body.get("id"))
        row=_player(db,pid)
        target="player:%d" % pid
        if row["deleted"] and action!="note": fail(409,"Account is deleted")
        if action=="ban":
            reason=body.get("reason","")
            if not isinstance(reason,str) or not 3<=len(reason.strip())<=200: fail(400,"Reason: 3-200 characters")
            db.execute("UPDATE players SET banned=1,ban_reason=? WHERE id=?",(reason.strip(),pid))
            db.execute("DELETE FROM sessions WHERE player=?",(pid,))
            audit(db,admin,"ban",target,reason.strip())
        elif action=="unban":
            db.execute("UPDATE players SET banned=0,ban_reason='' WHERE id=?",(pid,))
            audit(db,admin,"unban",target)
        elif action=="logout":
            count=db.execute("DELETE FROM sessions WHERE player=?",(pid,)).rowcount
            audit(db,admin,"logout_all",target,"%d sessions" % count)
        elif action=="rename":
            name=body.get("name")
            if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_]{3,20}",name): fail(400,"Name: 3-20 letters/numbers/underscore")
            if db.execute("SELECT id FROM players WHERE name=? AND id<>?",(name,pid)).fetchone(): fail(409,"Name unavailable")
            db.execute("UPDATE players SET name=? WHERE id=?",(name,pid))
            audit(db,admin,"rename",target,"%s -> %s" % (row["name"],name))
        elif action in ("grant","revoke"):
            _need(admin,"admin")
            item=body.get("item")
            if item not in services.ITEMS: fail(400,"Unknown item")
            if action=="grant": services.grant(db,pid,item,"admin:"+admin["name"],now)
            else: services.revoke(db,pid,item,now)
            audit(db,admin,action,target,item)
        elif action=="restore_save":
            _need(admin,"admin")
            rev=_int(body.get("rev"),"revision")
            old=db.execute("SELECT data FROM saves WHERE player=? AND rev=?",(pid,rev)).fetchone()
            if not old: fail(404,"Save not found")
            new_rev=services.store_save(db,pid,json.loads(old[0]),now,"admin restore")
            audit(db,admin,"restore_save",target,"rev %d -> rev %d" % (rev,new_rev))
        elif action=="reset_password":
            _need(admin,"admin")
            temporary="-".join(secrets.token_hex(3) for _ in range(4))
            db.execute("UPDATE players SET password=? WHERE id=?",(password_hash(temporary),pid))
            db.execute("DELETE FROM sessions WHERE player=?",(pid,))
            audit(db,admin,"reset_password",target)
            return {"ok":True,"temporary_password":temporary}
        elif action=="delete":
            _need(admin,"admin")
            if body.get("confirm")!=row["name"]: fail(400,"Type the player name to confirm")
            services.anonymize(db,pid,now,game._finish)
            audit(db,admin,"delete",target,row["name"])
        elif action=="clear_world_boss":
            _need(admin,"admin")
            from server import world_boss_week
            count=db.execute("DELETE FROM world_boss_hits WHERE player=? AND week=?",(pid,world_boss_week(now))).rowcount
            audit(db,admin,"clear_world_boss",target,"%d hits" % count)
        else: fail(404,"Unknown player action")
        return player_detail(game,db,pid,now)
    # ----- orders / ads -----
    if method=="GET" and path=="/admin/api/orders":
        status=q("status","all")
        sql="SELECT o.*,p.name FROM orders o JOIN players p ON p.id=o.player"+(" WHERE o.status=?" if status in ("pending","paid","refunded") else "")+" ORDER BY o.created DESC LIMIT 200"
        rows=db.execute(sql,(status,) if status in ("pending","paid","refunded") else ()).fetchall()
        return {"orders":[dict(x) for x in rows],"products":services.PRODUCTS}
    if method=="POST" and path=="/admin/api/order/refund":
        _need(admin,"admin")
        order=services.refund(db,body.get("id"),now)
        audit(db,admin,"refund","order:%s" % order["id"],"player %d, %s" % (order["player"],order["product"]))
        return {"order":order}
    if method=="GET" and path=="/admin/api/ads":
        today=day_of(now)
        by=db.execute("SELECT placement,COUNT(*) n FROM ad_rewards WHERE day>=? GROUP BY placement",(today-6,)).fetchall()
        top=db.execute("SELECT p.id,p.name,COUNT(*) n FROM ad_rewards a JOIN players p ON p.id=a.player WHERE a.day=? GROUP BY p.id ORDER BY n DESC LIMIT 20",(today,)).fetchall()
        return {"by_placement_7d":{r["placement"]:r["n"] for r in by},"top_today":[dict(x) for x in top],"series":_series(db,"SELECT day,COUNT(*) FROM ad_rewards WHERE day>=? GROUP BY day",14,now)}
    # ----- guilds / rankings -----
    if method=="GET" and path=="/admin/api/guilds":
        rows=db.execute("SELECT g.id,g.name,g.owner,p.name owner_name,COUNT(m.player) members FROM guilds g JOIN players p ON p.id=g.owner LEFT JOIN members m ON m.guild=g.id GROUP BY g.id,p.name ORDER BY members DESC,g.id LIMIT 300").fetchall()
        return {"guilds":[dict(x) for x in rows]}
    if method=="POST" and path in ("/admin/api/guild/rename","/admin/api/guild/disband"):
        _need(admin,"admin")
        gid=_int(body.get("id"))
        guild=db.execute("SELECT * FROM guilds WHERE id=?",(gid,)).fetchone()
        if not guild: fail(404,"Guild not found")
        if path.endswith("rename"):
            name=body.get("name")
            if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9 _-]{3,24}",name) or name.strip()!=name: fail(400,"Invalid guild name")
            if db.execute("SELECT id FROM guilds WHERE name=? AND id<>?",(name,gid)).fetchone(): fail(409,"Guild name unavailable")
            db.execute("UPDATE guilds SET name=? WHERE id=?",(name,gid))
            audit(db,admin,"guild_rename","guild:%d" % gid,"%s -> %s" % (guild["name"],name))
        else:
            db.execute("DELETE FROM members WHERE guild=?",(gid,))
            db.execute("UPDATE world_boss_hits SET guild=NULL WHERE guild=?",(gid,))
            db.execute("DELETE FROM guilds WHERE id=?",(gid,))
            audit(db,admin,"guild_disband","guild:%d" % gid,guild["name"])
        return {"ok":True}
    if method=="GET" and path=="/admin/api/rankings":
        from server import season_id,world_boss_week
        players=db.execute("SELECT id,name,wins,losses,banned FROM players WHERE deleted=0 AND wins+losses>0 ORDER BY wins DESC,losses,id LIMIT 50").fetchall()
        ranked=db.execute("SELECT p.id,p.name,s.rating,s.wins,s.losses,p.banned FROM season_stats s JOIN players p ON p.id=s.player WHERE s.season=? ORDER BY s.rating DESC LIMIT 50",(season_id(now),)).fetchall()
        boss=db.execute("SELECT p.id,p.name,SUM(h.damage) damage,COUNT(*) hits,p.banned FROM world_boss_hits h JOIN players p ON p.id=h.player WHERE h.week=? GROUP BY p.id ORDER BY damage DESC LIMIT 50",(world_boss_week(now),)).fetchall()
        return {"season":season_id(now),"players":[dict(x) for x in players],"ranked":[dict(x) for x in ranked],"world_boss":[dict(x) for x in boss]}
    # ----- settings -----
    if method=="GET" and path=="/admin/api/config": return {"config":services.config(db),"defaults":services.CONFIG_DEFAULTS,"test_payments":game.test_payments}
    if method=="POST" and path=="/admin/api/config":
        _need(admin,"admin")
        changes=services.clean_config(body.get("changes"))
        before=services.config(db)
        services.set_config(db,changes)
        audit(db,admin,"config","config",{k:[before[k],v] for k,v in changes.items() if before[k]!=v})
        return {"config":services.config(db)}
    # ----- admins -----
    if path.startswith("/admin/api/admins"):
        _need(admin,"owner")
        if method=="GET" and path=="/admin/api/admins":
            return {"admins":[dict(x) for x in db.execute("SELECT id,name,role,created,disabled,CASE WHEN totp_secret<>'' THEN 1 ELSE 0 END AS totp FROM admins ORDER BY id")]}
        if method=="POST" and path=="/admin/api/admins/create":
            aid=create_admin(db,body.get("name"),body.get("password"),body.get("role"),now)
            audit(db,admin,"admin_create","admin:%d" % aid,"%s (%s)" % (body.get("name"),body.get("role")))
            return {"ok":True,"id":aid}
        if method=="POST" and path in ("/admin/api/admins/disable","/admin/api/admins/enable","/admin/api/admins/reset_totp"):
            aid=_int(body.get("id"))
            if aid==admin["id"]: fail(409,"You cannot disable yourself")
            if not db.execute("SELECT id FROM admins WHERE id=?",(aid,)).fetchone(): fail(404,"Admin not found")
            if path.endswith("reset_totp"):
                # lost phone: the admin sets the authenticator up again after the next sign-in
                db.execute("UPDATE admins SET totp_secret='',totp_pending='',totp_last=0 WHERE id=?",(aid,))
                db.execute("DELETE FROM admin_sessions WHERE admin=?",(aid,))
                audit(db,admin,"totp_reset","admin:%d" % aid)
                return {"ok":True}
            off=path.endswith("disable")
            db.execute("UPDATE admins SET disabled=? WHERE id=?",(int(off),aid))
            if off: db.execute("DELETE FROM admin_sessions WHERE admin=?",(aid,))
            audit(db,admin,"admin_disable" if off else "admin_enable","admin:%d" % aid)
            return {"ok":True}
        fail(404,"Unknown admin endpoint")
    if method=="GET" and path=="/admin/api/audit":
        page=max(0,int(q("page","0"))) if q("page","0").isdigit() else 0
        rows=db.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100 OFFSET ?",(page*100,)).fetchall()
        return {"page":page,"entries":[dict(x) for x in rows]}
    fail(404,"Unknown admin endpoint")
