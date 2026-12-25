"""Player services: cloud save, shop (test payments only), ad reward ledger, account
self-service, public config / version info. Used by server.Game.dispatch.

Nothing here charges money by itself. Without --test-payments an order only completes when Google Play
confirms it (google_api.py), and that answers 501 until it is configured.
"""
import json
import re
import secrets
import community
import google_api
import store
from common import fail,password_hash,password_ok,valid_password,day_of

SCHEMA = """
CREATE TABLE IF NOT EXISTS saves(
 id INTEGER PRIMARY KEY, player INTEGER NOT NULL REFERENCES players(id), rev INTEGER NOT NULL,
 data TEXT NOT NULL, size INTEGER NOT NULL, created INTEGER NOT NULL, device TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS save_player ON saves(player,rev);
CREATE TABLE IF NOT EXISTS orders(
 id TEXT PRIMARY KEY, player INTEGER NOT NULL REFERENCES players(id), product TEXT NOT NULL,
 price_cents INTEGER NOT NULL, currency TEXT NOT NULL, provider TEXT NOT NULL, status TEXT NOT NULL,
 created INTEGER NOT NULL, completed INTEGER, refunded INTEGER, provider_ref TEXT UNIQUE);
CREATE INDEX IF NOT EXISTS order_player ON orders(player,created);
CREATE TABLE IF NOT EXISTS entitlements(
 player INTEGER NOT NULL REFERENCES players(id), item TEXT NOT NULL, source TEXT NOT NULL,
 granted INTEGER NOT NULL, revoked INTEGER, PRIMARY KEY(player,item));
CREATE TABLE IF NOT EXISTS ad_rewards(
 event TEXT PRIMARY KEY, player INTEGER NOT NULL REFERENCES players(id), placement TEXT NOT NULL,
 day INTEGER NOT NULL, created INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS ad_player_day ON ad_rewards(player,day);
CREATE TABLE IF NOT EXISTS config(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS activity(day INTEGER NOT NULL, player INTEGER NOT NULL REFERENCES players(id), PRIMARY KEY(day,player));
"""
PLAYER_COLUMNS = {"look":"TEXT NOT NULL DEFAULT ''","created":"INTEGER NOT NULL DEFAULT 0","last_seen":"INTEGER NOT NULL DEFAULT 0",
    "banned":"INTEGER NOT NULL DEFAULT 0","ban_reason":"TEXT NOT NULL DEFAULT ''","deleted":"INTEGER NOT NULL DEFAULT 0",
    "recovery":"TEXT NOT NULL DEFAULT ''","has_password":"INTEGER NOT NULL DEFAULT 1"}

ITEMS = sorted(store.ITEMS)
AD_PLACEMENTS = ("revive","double_coins")
SAVE_LIMIT = 200_000      # bytes of JSON per cloud save
SAVE_KEEP = 10            # revisions kept per player (older ones are removed)

CONFIG_DEFAULTS = {
    "maintenance": False, "news_de": "", "news_en": "",
    "shop_enabled": False, "spotlight": True, "ads_enabled": False,
    "ad_cap_revive": 10, "ad_cap_double_coins": 5,
    "latest_code": 0, "min_code": 0, "latest_version": "", "url_android": "", "url_web": "", "url_play": "", "url_ios": "",
    "support_email": "", "legal_imprint": "", "legal_privacy": "",
}
LONG_TEXTS = {"legal_imprint":3000,"legal_privacy":30000}

def migrate(db):
    import db as dbx
    db.executescript(dbx.schema(SCHEMA,getattr(db,"postgres",False)))
    for name,kind in PLAYER_COLUMNS.items():
        dbx.add_column(db,"players",name,kind)

# ---------- config ----------
def config(db):
    values=dict(CONFIG_DEFAULTS)
    for row in db.execute("SELECT key,value FROM config"):
        if row[0] in values:
            try: values[row[0]]=json.loads(row[1])
            except ValueError: pass
    return values

def clean_config(changes):
    """Validates admin changes; returns only known keys with the right type."""
    if not isinstance(changes,dict) or not changes: fail(400,"No settings")
    result={}
    for key,value in changes.items():
        if key not in CONFIG_DEFAULTS: fail(400,"Unknown setting: %s" % key)
        default=CONFIG_DEFAULTS[key]
        if isinstance(default,bool):
            if type(value) is not bool: fail(400,"%s must be true or false" % key)
        elif isinstance(default,int):
            if type(value) is not int or not 0<=value<=1_000_000: fail(400,"%s must be a whole number" % key)
        else:
            limit=LONG_TEXTS.get(key,500)
            if not isinstance(value,str) or len(value)>limit: fail(400,"%s must be text up to %d characters" % (key,limit))
            if key=="support_email" and value and not re.fullmatch(r"[^@\s<>\"']{1,64}@[A-Za-z0-9.-]{3,120}",value): fail(400,"support_email is not an e-mail address")
            if key.startswith("url_") and value and not re.fullmatch(r"https://[^\s\"'<>]{3,400}",value): fail(400,"%s must start with https://" % key)
        result[key]=value
    return result

def set_config(db,changes):
    for key,value in changes.items():
        db.execute("INSERT INTO config(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,json.dumps(value)))

def public_config(db,now):
    c=config(db)
    return {"maintenance":c["maintenance"],"news":{"de":c["news_de"],"en":c["news_en"]},
        "shop_enabled":c["shop_enabled"],"spotlight":store.spotlight(db,now) if c["shop_enabled"] and c["spotlight"] else [],"ads_enabled":c["ads_enabled"],"events":community.live_events(db,now),
        "google_client_id":google_api.client_id(),"min_code":c["min_code"]}

def site_info(db,now,realtime):
    """Everything the website shows without signing in. Empty links mean: not available yet."""
    c=config(db)
    catalogue=[{k:p[k] for k in ("id","title_de","title_en","text_de","text_en","pay","price","items","coins","crystals","scrap","badge","theme","ends","was")} for p in store.offers(db,now)]
    return {"downloads":{"web":c["url_web"],"play":c["url_play"],"apk":c["url_android"],"ios":c["url_ios"]},"version":c["latest_version"],
        "news":{"de":c["news_de"],"en":c["news_en"]},"events":community.live_events(db,now),"support_email":c["support_email"],
        "legal":{"imprint":c["legal_imprint"],"privacy":c["legal_privacy"]},"google_client_id":google_api.client_id(),
        "shop_enabled":c["shop_enabled"],"products":catalogue if c["shop_enabled"] else [],"looks":store.ITEMS,"live_arena":realtime}

def version_info(db):
    """Same format core/update_check.gd reads."""
    c=config(db)
    # The app on Android points to the Play Store as soon as there is a listing, else to the APK.
    urls={k:v for k,v in (("android",c["url_play"] or c["url_android"]),("web",c["url_web"]),("ios",c["url_ios"])) if v}
    return {"latest_code":c["latest_code"],"min_code":c["min_code"],"latest_version":c["latest_version"],"urls":urls}

# ---------- players ----------
def touch(db,pid,now):
    row=db.execute("SELECT last_seen,banned,deleted FROM players WHERE id=?",(pid,)).fetchone()
    if not row or row["deleted"]: fail(401,"Sign in required")
    if row["banned"]: fail(403,"Account suspended")
    if row["last_seen"]<now-60:
        db.execute("UPDATE players SET last_seen=? WHERE id=?",(now,pid))
    # Only write when there is something new: every write makes other requests wait.
    if not db.execute("SELECT 1 FROM activity WHERE day=? AND player=?",(day_of(now),pid)).fetchone():
        db.execute("INSERT OR IGNORE INTO activity(day,player) VALUES(?,?)",(day_of(now),pid))

def anonymize(db,pid,now,finish_match=None):
    """Account deletion: personal data and sessions go, match history stays anonymous."""
    row=db.execute("SELECT * FROM players WHERE id=?",(pid,)).fetchone()
    if not row: fail(404,"Player not found")
    if row["deleted"]: fail(409,"Account already deleted")
    guild=db.execute("SELECT g.id,g.owner FROM guilds g JOIN members m ON m.guild=g.id WHERE m.player=?",(pid,)).fetchone()
    db.execute("DELETE FROM members WHERE player=?",(pid,))
    if guild and guild["owner"]==pid:
        successor=db.execute("SELECT player FROM members WHERE guild=? ORDER BY officer DESC,player LIMIT 1",(guild["id"],)).fetchone()
        if successor:
            db.execute("UPDATE guilds SET owner=? WHERE id=?",(successor[0],guild["id"]))
            db.execute("UPDATE members SET officer=0 WHERE player=?",(successor[0],))
        else:
            db.execute("DELETE FROM guilds WHERE id=?",(guild["id"],))
    db.execute("DELETE FROM matches WHERE status='waiting' AND a=?",(pid,))
    if finish_match:
        for match in db.execute("SELECT * FROM matches WHERE status='active' AND (a=? OR b=?)",(pid,pid)).fetchall():
            finish_match(db,match,match["b"] if match["a"]==pid else match["a"],"forfeit")
    for table,column in (("sessions","player"),("saves","player"),("entitlements","player"),("activity","player"),("lobby_members","player"),("lobby_invites","player")):
        db.execute("DELETE FROM %s WHERE %s=?" % (table,column),(pid,))
    db.execute("DELETE FROM lobbies WHERE owner=?",(pid,))
    db.execute("DELETE FROM friends WHERE lo=? OR hi=?",(pid,pid))
    community.forget(db,pid)
    db.execute("DELETE FROM identities WHERE player=?",(pid,))
    db.execute("DELETE FROM device_codes WHERE player=?",(pid,))
    db.execute("UPDATE players SET recovery='' WHERE id=?",(pid,))
    db.execute("UPDATE players SET name=?,password=?,deleted=1,banned=0,ban_reason='',look='',last_seen=? WHERE id=?",
        ("deleted_%d" % pid,password_hash(secrets.token_hex(24)),now,pid))

def export_player(db,pid):
    """Everything stored about one player (data access request)."""
    row=db.execute("SELECT id,name,created,last_seen,wins,losses,banned,ban_reason,deleted,look FROM players WHERE id=?",(pid,)).fetchone()
    if not row: fail(404,"Player not found")
    def rows(sql): return [dict(x) for x in db.execute(sql,(pid,)).fetchall()]
    return {"player":dict(row),"community":community.export(db,pid),
        "sign_in":rows("SELECT provider,created FROM identities WHERE player=?"),
        "guild":rows("SELECT g.id,g.name,m.officer FROM members m JOIN guilds g ON g.id=m.guild WHERE m.player=?"),
        "saves":rows("SELECT rev,created,size,device FROM saves WHERE player=? ORDER BY rev DESC"),
        "latest_save":(lambda r: json.loads(r[0]) if r else None)(db.execute("SELECT data FROM saves WHERE player=? ORDER BY rev DESC LIMIT 1",(pid,)).fetchone()),
        "orders":rows("SELECT id,product,price_cents,currency,provider,status,created,completed,refunded FROM orders WHERE player=? ORDER BY created"),
        "entitlements":rows("SELECT item,source,granted,revoked FROM entitlements WHERE player=?"),
        "ad_rewards":rows("SELECT placement,day,created FROM ad_rewards WHERE player=? ORDER BY created"),
        "season_stats":rows("SELECT season,rating,wins,losses,draws FROM season_stats WHERE player=?"),
        "world_boss_hits":rows("SELECT week,day,damage FROM world_boss_hits WHERE player=?"),
        "friends":[dict(x) for x in db.execute("SELECT CASE WHEN lo=? THEN hi ELSE lo END AS player,accepted FROM friends WHERE lo=? OR hi=?",(pid,pid,pid))],
        "active_days":[r[0] for r in db.execute("SELECT day FROM activity WHERE player=? ORDER BY day",(pid,))]}

# ---------- cloud save ----------
def latest_save(db,pid):
    return db.execute("SELECT rev,data,created,size,device FROM saves WHERE player=? ORDER BY rev DESC LIMIT 1",(pid,)).fetchone()

def store_save(db,pid,data,now,device=""):
    text=json.dumps(data,separators=(",",":"),allow_nan=False)
    if len(text.encode())>SAVE_LIMIT: fail(413,"Save too large")
    current=latest_save(db,pid)
    rev=(current["rev"] if current else 0)+1
    db.execute("INSERT INTO saves(player,rev,data,size,created,device) VALUES(?,?,?,?,?,?)",(pid,rev,text,len(text.encode()),now,device))
    db.execute("DELETE FROM saves WHERE player=? AND rev<=?",(pid,rev-SAVE_KEEP))
    return rev

def valid_save(data):
    if not isinstance(data,dict): return False
    version=data.get("version")
    # Godot sends numbers as floats (1.0); accept whole numbers only.
    return (type(version) is int or (type(version) is float and version.is_integer())) and version>=1

def _save(db,method,path,body,pid,now):
    if method=="GET" and path=="/save":
        row=latest_save(db,pid)
        if not row: return {"rev":0,"data":None}
        return {"rev":row["rev"],"saved":row["created"],"size":row["size"],"device":row["device"],"data":json.loads(row["data"])}
    if method=="GET" and path=="/save/history":
        return {"saves":[dict(x) for x in db.execute("SELECT rev,created,size,device FROM saves WHERE player=? ORDER BY rev DESC",(pid,))]}
    if method=="POST" and path=="/save":
        data,base,device=body.get("data"),body.get("base_rev"),body.get("device","")
        if not valid_save(data): fail(400,"Invalid save")
        if type(base) is not int or base<0: fail(400,"Invalid base revision")
        if not isinstance(device,str) or len(device)>40: fail(400,"Invalid device")
        current=latest_save(db,pid)
        current_rev=current["rev"] if current else 0
        # Never overwrite a newer cloud save by accident: the client must say which revision it replaces.
        if base!=current_rev and body.get("force") is not True:
            raise _conflict(current_rev,current["created"] if current else 0)
        return {"rev":store_save(db,pid,data,now,device),"saved":now}
    fail(404,"Unknown save endpoint")

def _conflict(rev,saved):
    from common import APIError
    error=APIError(409,"Cloud save is newer")
    error.extra={"rev":rev,"saved":saved}
    return error

# ---------- shop ----------
def owned(db,pid):
    return [r[0] for r in db.execute("SELECT item FROM entitlements WHERE player=? AND revoked IS NULL ORDER BY item",(pid,))]

def grant(db,pid,item,source,now):
    if item not in ITEMS: fail(400,"Unknown item")
    db.execute("INSERT INTO entitlements(player,item,source,granted,revoked) VALUES(?,?,?,?,NULL) ON CONFLICT(player,item) DO UPDATE SET source=excluded.source,granted=excluded.granted,revoked=NULL WHERE entitlements.revoked IS NOT NULL",(pid,item,source,now))

def revoke(db,pid,item,now):
    db.execute("UPDATE entitlements SET revoked=? WHERE player=? AND item=? AND revoked IS NULL",(now,pid,item))
    store.drop_look(db,pid,owned(db,pid))

def fulfil(db,row,reference,now):
    """Marks an order as paid and hands out what it contained when it was placed."""
    db.execute("UPDATE orders SET status='paid',completed=?,provider_ref=? WHERE id=?",(now,reference,row["id"]))
    for item in store.order_items(row): grant(db,row["player"],item,"order:"+row["id"],now)

def refund(db,order_id,now):
    if not isinstance(order_id,str) or len(order_id)>40: fail(400,"Invalid order")
    order=db.execute("SELECT * FROM orders WHERE id=?",(order_id,)).fetchone()
    if not order: fail(404,"Order not found")
    if order["status"]!="paid": fail(409,"Only paid orders can be refunded")
    if order["currency"]!="EUR": fail(409,"Only purchases with real money can be refunded")
    db.execute("UPDATE orders SET status='refunded',refunded=? WHERE id=?",(now,order_id))
    others=[store.order_items(r) for r in db.execute("SELECT * FROM orders WHERE player=? AND status='paid'",(order["player"],)).fetchall()]
    others+=[json.loads(r[0]) for r in db.execute("SELECT g.items FROM gifts g JOIN gift_claims c ON c.gift=g.id WHERE c.player=?",(order["player"],)).fetchall()]
    for item in store.order_items(order):
        source=db.execute("SELECT source FROM entitlements WHERE player=? AND item=? AND revoked IS NULL",(order["player"],item)).fetchone()
        # Keep looks that also came from another purchase, a code, a gift or the support team.
        if source and source[0].startswith("order:") and not any(item in items for items in others): revoke(db,order["player"],item,now)
    return dict(db.execute("SELECT * FROM orders WHERE id=?",(order_id,)).fetchone())

def take_back(db,references,now):
    """Purchases Google refunded: the looks go as well. Returns how many were new."""
    count=0
    for reference in references:
        order=db.execute("SELECT id FROM orders WHERE provider_ref=? AND status='paid'",(reference,)).fetchone()
        if order: refund(db,order[0],now); count+=1
    return count

def _shop(db,method,path,body,pid,now,test_payments,checked):
    settings=config(db)
    have=owned(db,pid)
    payments="test" if test_payments else "google" if google_api.play_ready() else ""
    if method=="GET" and path=="/shop":
        return {"enabled":settings["shop_enabled"],"test_payments":test_payments,"payments":payments,"account_tag":google_api.account_tag(pid),
            "products":store.shop_view(db,pid,now,have) if settings["shop_enabled"] else [],"owned":have}
    if method=="POST" and path in ("/shop/order","/shop/claim"):
        if not settings["shop_enabled"]: fail(403,"Shop is closed")
        entry=store.offer(db,body.get("product"),now)
        if not entry: fail(400,"Unknown product")
        if (entry["pay"]=="eur")!=(path=="/shop/order"): fail(400,"Wrong way to buy this product")
        if entry["items"] and all(i in have for i in entry["items"]) and not any(entry[c] for c in store.CURRENCIES): fail(409,"Already owned")
        if store.bought_count(db,pid,entry["id"])>=entry["per_player"]: fail(409,"Limit reached for this offer")
        if type(body.get("price",entry["price"])) not in (int,float) or body.get("price",entry["price"])!=entry["price"]: fail(409,"The price has changed, please look again")
        if path=="/shop/order":
            if not payments: fail(501,"Purchases are not available yet")
            waiting=store.open_order(db,pid,entry,payments)         # looked at the price and went back: no new order each time
            order_id=waiting["id"] if waiting else store.new_order(db,pid,entry,payments,"pending",now)
            return {"order":order_id,"product":entry["id"],"provider":payments,"price_cents":entry["price"],"currency":"EUR","play_id":entry["play_id"]}
        # Paid with coins or crystals from the game (the game takes them off), or free.
        order_id=store.new_order(db,pid,entry,"game","paid",now)
        gift=store.add_gift(db,pid,entry["title_de"],entry["title_en"],now,entry,source="order:"+order_id)
        return {"order":order_id,"gift":gift,"pay":entry["pay"],"price":entry["price"]}
    if method=="POST" and path=="/shop/test/complete":
        if not test_payments: fail(403,"Test payments are off")
        order=_own_order(db,pid,body.get("order"),"test")
        if order["status"]=="pending": fulfil(db,order,"test-"+order["id"],now)
        elif order["status"]!="paid": fail(409,"Order is %s" % order["status"])
        return {"order":order["id"],"status":"paid","owned":owned(db,pid)}
    if method=="POST" and path=="/shop/google/verify":
        # server.Game already asked Google (outside of the database transaction): paid, by this player, not taken back.
        # The app only names the product and the receipt. Whoever paid gets it, even if the order got lost on the way,
        # the offer has ended since or the shop is closed.
        order=db.execute("SELECT * FROM orders WHERE provider_ref=?",(checked["reference"],)).fetchone()
        if order and order["player"]!=pid: fail(409,"This purchase was already used")
        if order and order["status"]!="paid": fail(409,"This purchase was refunded")
        if not order:
            order=store.open_order(db,pid,checked["product"],"google",paid=True)
            if not order:
                number=store.new_order(db,pid,checked["product"],"google","pending",now)
                order=db.execute("SELECT * FROM orders WHERE id=?",(number,)).fetchone()
            fulfil(db,order,checked["reference"],now)
            # Purchases by license testers cost nothing and are not income.
            if checked["test"]: db.execute("UPDATE orders SET provider='google_test' WHERE id=?",(order["id"],))
        return {"order":order["id"],"product":order["product"],"status":"paid","owned":owned(db,pid)}
    fail(404,"Unknown shop endpoint")

def _own_order(db,pid,order_id,provider):
    if not isinstance(order_id,str) or len(order_id)>40: fail(400,"Invalid order")
    order=db.execute("SELECT * FROM orders WHERE id=? AND player=?",(order_id,pid)).fetchone()
    if not order or order["provider"]!=provider: fail(404,"Order not found")
    return order

# ---------- rewarded ads ----------
def _ads(db,method,path,body,pid,now):
    settings=config(db)
    if method!="POST" or path!="/ads/reward": fail(404,"Unknown ads endpoint")
    if not settings["ads_enabled"]: fail(403,"Ads are off")
    placement,event=body.get("placement"),body.get("event")
    if placement not in AD_PLACEMENTS: fail(400,"Unknown placement")
    if not isinstance(event,str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,64}",event): fail(400,"Invalid reward event")
    cap=int(settings["ad_cap_"+placement])
    existing=db.execute("SELECT player,placement FROM ad_rewards WHERE event=?",(event,)).fetchone()
    day=day_of(now)
    used=lambda: db.execute("SELECT COUNT(*) FROM ad_rewards WHERE player=? AND placement=? AND day=?",(pid,placement,day)).fetchone()[0]
    if existing:
        if existing["player"]!=pid or existing["placement"]!=placement: fail(409,"Reward event already used")
        return {"granted":True,"duplicate":True,"placement":placement,"left_today":max(0,cap-used())}
    if used()>=cap: fail(429,"Daily limit reached")
    db.execute("INSERT INTO ad_rewards(event,player,placement,day,created) VALUES(?,?,?,?,?)",(event,pid,placement,day,now))
    return {"granted":True,"duplicate":False,"placement":placement,"left_today":max(0,cap-used())}

# ---------- account self-service ----------
def new_recovery(db,pid):
    """A code to set a new password without an e-mail address. Only its hash is stored."""
    code=store.random_code()+"-"+store.random_code()
    db.execute("UPDATE players SET recovery=? WHERE id=?",(password_hash(code),pid))
    return code

def _proof(db,pid,body,field="password"):
    """Password check; accounts that only use Google type their player name instead."""
    row=db.execute("SELECT name,password,has_password FROM players WHERE id=?",(pid,)).fetchone()
    if row["has_password"]:
        if not isinstance(body.get(field),str) or len(body[field])>128 or not password_ok(row["password"],body[field]): fail(401,"Invalid credentials")
    elif body.get("confirm")!=row["name"]: fail(400,"Type your player name to confirm")

def _account(db,method,path,body,pid,now,token_hash_value,finish_match,checked):
    if method=="GET" and path=="/account":
        row=db.execute("SELECT name,created,recovery,has_password FROM players WHERE id=?",(pid,)).fetchone()
        google=db.execute("SELECT 1 FROM identities WHERE provider='google' AND player=?",(pid,)).fetchone()
        save=latest_save(db,pid)
        return {"id":pid,"name":row["name"],"created":row["created"],"has_password":bool(row["has_password"]),"has_recovery":row["recovery"]!="",
            "google":bool(google),"owned":owned(db,pid),"inbox":store.inbox_count(db,pid,now),"save":{"rev":save["rev"],"saved":save["created"],"device":save["device"]} if save else None,
            "answers":db.execute("SELECT COUNT(*) FROM tickets WHERE player=? AND seen=0",(pid,)).fetchone()[0],
            "orders":[dict(r) for r in db.execute("SELECT id,title,product,price_cents,currency,provider,status,created FROM orders WHERE player=? AND status<>'pending' ORDER BY created DESC LIMIT 50",(pid,))]}
    if method=="POST" and path=="/account/password":
        _proof(db,pid,body,"old")
        if not valid_password(body.get("new")): fail(400,"Password: 10-128 characters")
        db.execute("UPDATE players SET password=?,has_password=1 WHERE id=?",(password_hash(body["new"]),pid))
        db.execute("DELETE FROM sessions WHERE player=? AND token<>?",(pid,token_hash_value))
        return {"ok":True}
    if method=="POST" and path=="/account/recovery":
        _proof(db,pid,body)
        return {"recovery_code":new_recovery(db,pid)}
    if method=="POST" and path=="/account/google/link":
        if db.execute("SELECT 1 FROM identities WHERE provider='google' AND (subject=? OR player=?)",(checked,pid)).fetchone(): fail(409,"This Google account is already linked")
        db.execute("INSERT INTO identities VALUES('google',?,?,?)",(checked,pid,now))
        return {"ok":True}
    if method=="POST" and path=="/account/google/unlink":
        if not db.execute("SELECT has_password FROM players WHERE id=?",(pid,)).fetchone()[0]: fail(409,"Set a password first")
        db.execute("DELETE FROM identities WHERE provider='google' AND player=?",(pid,))
        return {"ok":True}
    if method=="POST" and path=="/account/delete":
        _proof(db,pid,body)
        anonymize(db,pid,now,finish_match)
        return {"ok":True,"deleted":True}
    if method=="GET" and path=="/account/export":
        return export_player(db,pid)
    fail(404,"Unknown account endpoint")

def dispatch(game,db,method,path,body,pid,now,token_hash_value,query,checked=None):
    if path=="/save" or path.startswith("/save/"): return _save(db,method,path,body,pid,now)
    if method=="POST" and path=="/look": return store.set_look(db,pid,body,owned(db,pid))
    if path=="/shop" or path.startswith("/shop/"): return _shop(db,method,path,body,pid,now,game.test_payments,checked)
    if path.startswith("/ads/"): return _ads(db,method,path,body,pid,now)
    if path=="/account" or path.startswith("/account/"): return _account(db,method,path,body,pid,now,token_hash_value,game._finish,checked)
    if method=="POST" and path=="/inbox/claim":
        return dict(store.claim_gift(db,pid,body.get("id"),body.get("device"),now,lambda *a: grant(*a)),owned=owned(db,pid))
    return community.dispatch(game,db,method,path,body,pid,now,query)
