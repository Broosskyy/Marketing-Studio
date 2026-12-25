"""Shop catalogue, vouchers and inbox. Products are kept in the database so the owner can add and
change packages in the dashboard, without touching code.

Rules the server enforces (not only the dashboard):
 - a product for real money contains looks only: no coins, crystals or scrap, nothing random;
 - an order keeps its own copy of price and contents, so later edits never change what was bought;
 - every code and gift works once per player, also when two requests arrive at the same time.
"""
import json
import os
import re
import secrets
from common import fail

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(
 id TEXT PRIMARY KEY, title_de TEXT NOT NULL, title_en TEXT NOT NULL,
 text_de TEXT NOT NULL DEFAULT '', text_en TEXT NOT NULL DEFAULT '',
 pay TEXT NOT NULL, price INTEGER NOT NULL DEFAULT 0, items TEXT NOT NULL DEFAULT '[]',
 coins INTEGER NOT NULL DEFAULT 0, crystals INTEGER NOT NULL DEFAULT 0, scrap INTEGER NOT NULL DEFAULT 0,
 badge TEXT NOT NULL DEFAULT '', sort INTEGER NOT NULL DEFAULT 100, active INTEGER NOT NULL DEFAULT 0,
 starts INTEGER NOT NULL DEFAULT 0, ends INTEGER NOT NULL DEFAULT 0, per_player INTEGER NOT NULL DEFAULT 1,
 play_id TEXT NOT NULL DEFAULT '', created INTEGER NOT NULL DEFAULT 0, updated INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS vouchers(
 code TEXT PRIMARY KEY, title TEXT NOT NULL, items TEXT NOT NULL DEFAULT '[]',
 coins INTEGER NOT NULL DEFAULT 0, crystals INTEGER NOT NULL DEFAULT 0, scrap INTEGER NOT NULL DEFAULT 0,
 max_uses INTEGER NOT NULL DEFAULT 1, uses INTEGER NOT NULL DEFAULT 0, expires INTEGER NOT NULL DEFAULT 0,
 active INTEGER NOT NULL DEFAULT 1, batch TEXT NOT NULL DEFAULT '', created INTEGER NOT NULL, created_by TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS voucher_uses(
 code TEXT NOT NULL REFERENCES vouchers(code), player INTEGER NOT NULL REFERENCES players(id),
 at INTEGER NOT NULL, PRIMARY KEY(code,player));
CREATE TABLE IF NOT EXISTS gifts(
 id INTEGER PRIMARY KEY, player INTEGER REFERENCES players(id), title_de TEXT NOT NULL, title_en TEXT NOT NULL,
 text_de TEXT NOT NULL DEFAULT '', text_en TEXT NOT NULL DEFAULT '', items TEXT NOT NULL DEFAULT '[]',
 coins INTEGER NOT NULL DEFAULT 0, crystals INTEGER NOT NULL DEFAULT 0, scrap INTEGER NOT NULL DEFAULT 0,
 created INTEGER NOT NULL, expires INTEGER NOT NULL DEFAULT 0, source TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS gift_player ON gifts(player,id);
CREATE TABLE IF NOT EXISTS gift_claims(
 gift INTEGER NOT NULL REFERENCES gifts(id), player INTEGER NOT NULL REFERENCES players(id),
 at INTEGER NOT NULL, device TEXT NOT NULL DEFAULT '', PRIMARY KEY(gift,player));
"""

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"looks.json"),encoding="utf-8") as _file:
    LOOKS = json.load(_file)
# "supporter" is the badge of the supporter pack, "pass_premium_s1" the premium track of season 1.
EXTRAS = {"supporter":{"kind":"badge","de":"Unterstützer-Abzeichen","en":"Supporter badge","how":"store"},
    "pass_premium_s1":{"kind":"pass","de":"Pass Premium, Saison 1","en":"Pass Premium, season 1","how":"store"}}
ITEMS = {key:value for key,value in {**LOOKS,**EXTRAS}.items() if value["how"]!="start"}
# Item names used before the game got its wardrobe.
OLD_NAMES = {"skin_neon":"mech_neon","skin_magma":"mech_magma","skin_chrome":"mech_chrome","skin_founder":"mech_founder","fx_neon":"blast_neon"}
PAY = ("eur","coins","crystals","free")
BADGES = ("","new","limited","popular")
CURRENCIES = ("coins","crystals","scrap")
CURRENCY_LIMIT = {"coins":100_000,"crystals":500,"scrap":1000}
MAX_ITEMS = 12

# First catalogue (prices: docs/08_MONETARISIERUNG_UND_APP.md). Only used once, for an empty database.
STARTER = [
    ("supporter_pack","Unterstützer-Paket","Supporter Pack","Gründer-Mech, Regenbogen-Laser, Goldkreis und Abzeichen.","Founder mech, rainbow laser, golden orbit and badge.",399,["supporter","mech_founder","beam_rainbow","aura_crown"],"popular"),
    ("skin_neon","Mech-Skin Neon","Mech skin Neon","","",199,["mech_neon"],""),
    ("skin_magma","Mech-Skin Magma","Mech skin Magma","","",199,["mech_magma"],""),
    ("skin_chrome","Mech-Skin Chrom","Mech skin Chrome","","",199,["mech_chrome"],""),
    ("fx_neon","Explosion Neon","Neon explosion","","",199,["blast_neon"],""),
    ("pass_premium_s1","Destroyer Pass Premium (Saison 1)","Destroyer Pass Premium (Season 1)","Zusätzliche Looks auf der Premium-Spur. Keine Stärke.","Extra looks on the premium track. No power.",499,["pass_premium_s1"],""),
]

# ---------- worn look (what other players see) ----------
LOOK_KINDS = ("mech","beam","aura")
def look(raw):
    """Stored look as a dict; anything unknown is left out."""
    try: value=json.loads(raw or "{}")
    except ValueError: value={}
    return {k:value[k] for k in LOOK_KINDS if isinstance(value,dict) and value.get(k) in LOOKS and LOOKS[value[k]]["kind"]==k}

def may_wear(item,owned):
    """Bought looks need the server's own record; looks earned by playing trust the game."""
    how=LOOKS[item]["how"]
    return item in owned or how not in ("store","premium") or (how=="premium" and "pass_premium_s1" in owned)

def set_look(db,pid,body,owned):
    result={}
    for kind in LOOK_KINDS:
        item=body.get(kind,"")
        if item=="": continue
        if not isinstance(item,str) or item not in LOOKS or LOOKS[item]["kind"]!=kind: fail(400,"Unknown look")
        if not may_wear(item,owned): fail(403,"Look not owned")
        if LOOKS[item]["how"]!="start": result[kind]=item
    db.execute("UPDATE players SET look=? WHERE id=?",(json.dumps(result),pid))
    return {"look":result}

def drop_look(db,pid,owned):
    """After a refund: take off what is no longer owned."""
    worn=look(db.execute("SELECT look FROM players WHERE id=?",(pid,)).fetchone()[0])
    db.execute("UPDATE players SET look=? WHERE id=?",(json.dumps({k:v for k,v in worn.items() if may_wear(v,owned)}),pid))

def migrate(db,now):
    import db as dbx
    postgres=getattr(db,"postgres",False)
    db.executescript(dbx.schema(SCHEMA,postgres))
    dbx.add_column(db,"orders","items","TEXT NOT NULL DEFAULT ''")
    dbx.add_column(db,"orders","title","TEXT NOT NULL DEFAULT ''")
    for old,new in OLD_NAMES.items():
        for row in db.execute("SELECT player FROM entitlements WHERE item=?",(old,)).fetchall():
            db.execute("DELETE FROM entitlements WHERE item=? AND player=?",(new,row[0]))
            db.execute("UPDATE entitlements SET item=? WHERE item=? AND player=?",(new,old,row[0]))
    if not db.execute("SELECT value FROM config WHERE key='catalogue_started'").fetchone():
        for sort,(pid,de,en,text_de,text_en,price,items,badge) in enumerate(STARTER):
            db.execute("INSERT OR IGNORE INTO products(id,title_de,title_en,text_de,text_en,pay,price,items,badge,sort,active,play_id,created,updated) VALUES(?,?,?,?,?,'eur',?,?,?,?,1,?,?,?)",
                (pid,de,en,text_de,text_en,price,json.dumps(items),badge,10*(sort+1),pid,now,now))
        db.execute("INSERT INTO config(key,value) VALUES('catalogue_started','true')")

# ---------- checks ----------
def _text(value,name,limit,required=False):
    if not isinstance(value,str): fail(400,"%s must be text" % name)
    value=value.strip()
    if len(value)>limit: fail(400,"%s: up to %d characters" % (name,limit))
    if required and not value: fail(400,"%s is missing" % name)
    return value

def _number(value,name,low,high):
    if type(value) is not int or not low<=value<=high: fail(400,"%s: whole number from %d to %d" % (name,low,high))
    return value

def contents(body):
    """Validated contents of a package, voucher or gift: looks plus earned currencies."""
    items=body.get("items",[])
    if not isinstance(items,list) or len(items)>MAX_ITEMS or any(not isinstance(i,str) or i not in ITEMS for i in items): fail(400,"Unknown item")
    if len(set(items))!=len(items): fail(400,"Item listed twice")
    return dict({"items":items},**{c:_number(body.get(c,0),c,0,CURRENCY_LIMIT[c]) for c in CURRENCIES})

def clean_product(body):
    pid=body.get("id")
    if not isinstance(pid,str) or not re.fullmatch(r"[a-z][a-z0-9_]{2,39}",pid): fail(400,"Product ID: 3-40 small letters, numbers and _")
    result=contents(body)
    result["id"]=pid
    for name,limit,required in (("title_de",40,True),("title_en",40,True),("text_de",200,False),("text_en",200,False)):
        result[name]=_text(body.get(name,""),name,limit,required)
    result["pay"]=body.get("pay")
    if result["pay"] not in PAY: fail(400,"Unknown payment type")
    if result["pay"]=="eur":
        # Fair play: money never buys anything that makes a player stronger.
        if any(result[c] for c in CURRENCIES): fail(400,"Products for real money may contain looks only")
        result["price"]=_number(body.get("price",0),"price",49,9999)
        result["per_player"]=1
    else:
        result["price"]=0 if result["pay"]=="free" else _number(body.get("price",0),"price",1,1_000_000)
        result["per_player"]=_number(body.get("per_player",1),"per_player",1,100)
    if not result["items"] and not any(result[c] for c in CURRENCIES): fail(400,"The package is empty")
    result["badge"]=body.get("badge","")
    if result["badge"] not in BADGES: fail(400,"Unknown badge")
    result["sort"]=_number(body.get("sort",100),"sort",0,9999)
    if type(body.get("active",False)) is not bool: fail(400,"active must be true or false")
    result["active"]=int(body.get("active",False))
    for name in ("starts","ends"): result[name]=_number(body.get(name,0),name,0,4_102_444_800)
    if result["ends"] and result["ends"]<=result["starts"]: fail(400,"The end must be after the start")
    result["play_id"]=_text(body.get("play_id",""),"play_id",80) or pid
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.]{2,79}",result["play_id"]): fail(400,"Invalid Google Play product ID")
    return result

# ---------- products ----------
def product_view(row):
    result={k:row[k] for k in ("id","title_de","title_en","text_de","text_en","pay","price","coins","crystals","scrap","badge","sort","starts","ends","per_player","play_id")}
    result["items"]=json.loads(row["items"]); result["active"]=bool(row["active"])
    return result

def products(db):
    return [product_view(r) for r in db.execute("SELECT * FROM products ORDER BY sort,id")]

def product(db,pid):
    row=db.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone() if isinstance(pid,str) and len(pid)<=40 else None
    return product_view(row) if row else None

def on_sale(entry,now):
    return entry["active"] and entry["starts"]<=now and (not entry["ends"] or now<entry["ends"])

def save_product(db,body,now):
    entry=clean_product(body)
    before=product(db,entry["id"])
    if body.get("create") is True and before: fail(409,"Product ID already exists")
    # Google only tells us its own product ID: one ID, one offer. Otherwise a cheap one could pay for an expensive one.
    if entry["pay"]=="eur" and db.execute("SELECT 1 FROM products WHERE pay='eur' AND play_id=? AND id<>?",(entry["play_id"],entry["id"])).fetchone(): fail(409,"Another offer already uses this Google Play product ID")
    columns=("title_de","title_en","text_de","text_en","pay","price","coins","crystals","scrap","badge","sort","active","starts","ends","per_player","play_id")
    values=[entry[c] for c in columns]+[json.dumps(entry["items"]),now]
    if before: db.execute("UPDATE products SET %s,items=?,updated=? WHERE id=?" % ",".join(c+"=?" for c in columns),values+[entry["id"]])
    else: db.execute("INSERT INTO products(%s,items,updated,created,id) VALUES(%s)" % (",".join(columns),",".join("?"*(len(columns)+4))),values+[now,entry["id"]])
    return before,product(db,entry["id"])

def delete_product(db,pid):
    entry=product(db,pid)
    if not entry: fail(404,"Product not found")
    if db.execute("SELECT 1 FROM orders WHERE product=? LIMIT 1",(pid,)).fetchone(): fail(409,"Already ordered: switch it off instead of deleting it")
    db.execute("DELETE FROM products WHERE id=?",(pid,))
    return entry

def bought_count(db,pid,product_id):
    return db.execute("SELECT COUNT(*) FROM orders WHERE player=? AND product=? AND status='paid'",(pid,product_id)).fetchone()[0]

def shop_view(db,pid,now,have):
    result=[]
    for entry in products(db):
        if not on_sale(entry,now): continue
        has_all=bool(entry["items"]) and all(i in have for i in entry["items"]) and not any(entry[c] for c in CURRENCIES)
        left=max(0,entry["per_player"]-bought_count(db,pid,entry["id"]))
        result.append(dict({k:v for k,v in entry.items() if k not in ("active","sort")},left=0 if has_all else left,owned=has_all or (entry["pay"]=="eur" and left==0)))
    return result

def new_order(db,pid,entry,provider,status,now):
    order_id="o_"+secrets.token_hex(10)
    currency="EUR" if entry["pay"]=="eur" else entry["pay"].upper()
    db.execute("INSERT INTO orders(id,player,product,price_cents,currency,provider,status,created,completed,items,title) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (order_id,pid,entry["id"],entry["price"],currency,provider,status,now,now if status=="paid" else None,json.dumps(entry["items"]),entry["title_de"]))
    return order_id

def open_order(db,pid,entry,provider,paid=False):
    """The newest order for this offer that was placed but not paid. paid: also if the offer has changed since,
    because the player gets what was shown when they ordered."""
    row=db.execute("SELECT * FROM orders WHERE player=? AND product=? AND provider=? AND status='pending' ORDER BY created DESC,id DESC LIMIT 1",(pid,entry["id"],provider)).fetchone()
    return row if row and (paid or (row["price_cents"]==entry["price"] and order_items(row)==entry["items"])) else None

def by_play_id(db,play_id):
    """Also offers that are switched off: somebody may still pay for them."""
    row=db.execute("SELECT * FROM products WHERE pay='eur' AND play_id=? ORDER BY active DESC,created LIMIT 1",(play_id,)).fetchone()
    return product(db,row["id"]) if row else None

def order_items(row):
    """What this order contained when it was placed."""
    if row["items"]: return json.loads(row["items"])
    return next(([OLD_NAMES.get(i,i) for i in p[6]] for p in STARTER if p[0]==row["product"]),[])

# ---------- gifts (inbox) ----------
def add_gift(db,pid,title_de,title_en,now,reward,text_de="",text_en="",expires=0,source=""):
    """pid None: for every player."""
    return db.execute("INSERT INTO gifts(player,title_de,title_en,text_de,text_en,items,coins,crystals,scrap,created,expires,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (pid,title_de,title_en,text_de,text_en,json.dumps(reward.get("items",[])),reward.get("coins",0),reward.get("crystals",0),reward.get("scrap",0),now,expires,source)).lastrowid

def gift_view(row):
    result={k:row[k] for k in ("id","title_de","title_en","text_de","text_en","coins","crystals","scrap","created","expires")}
    result["items"]=json.loads(row["items"])
    return result

OPEN_GIFTS=" FROM gifts g WHERE (g.player=? OR (g.player IS NULL AND g.created>=?)) AND (g.expires=0 OR g.expires>?) AND NOT EXISTS(SELECT 1 FROM gift_claims c WHERE c.gift=g.id AND c.player=?)"
def inbox(db,pid,now):
    joined=db.execute("SELECT created FROM players WHERE id=?",(pid,)).fetchone()[0]
    # Messages to everybody reach accounts that existed then, plus newcomers of the following 30 days.
    return [gift_view(r) for r in db.execute("SELECT g.*"+OPEN_GIFTS+" ORDER BY g.id DESC LIMIT 50",(pid,joined-30*86400,now,pid))]

def inbox_count(db,pid,now):
    joined=db.execute("SELECT created FROM players WHERE id=?",(pid,)).fetchone()[0]
    return db.execute("SELECT COUNT(*)"+OPEN_GIFTS,(pid,joined-30*86400,now,pid)).fetchone()[0]

def claim_gift(db,pid,gift_id,device,now,grant):
    """The same device may ask again (lost answer) and gets the same reward; it remembers what it already added."""
    if type(gift_id) is not int or not 1<=gift_id<=2**53-1: fail(400,"Invalid gift")
    if not isinstance(device,str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,64}",device): fail(400,"Invalid device")
    row=db.execute("SELECT * FROM gifts WHERE id=? AND (player=? OR player IS NULL)",(gift_id,pid)).fetchone()
    if not row: fail(404,"Gift not found")
    used=db.execute("SELECT device FROM gift_claims WHERE gift=? AND player=?",(gift_id,pid)).fetchone()
    if used:
        if used[0]!=device: fail(409,"Already collected on another device")
    else:
        if row["expires"] and row["expires"]<=now: fail(410,"This gift has expired")
        db.execute("INSERT INTO gift_claims(gift,player,at,device) VALUES(?,?,?,?)",(gift_id,pid,now,device))
        for item in json.loads(row["items"]): grant(db,pid,item,row["source"] or "gift:%d" % gift_id,now)
    view=gift_view(row)
    return {"gift":gift_id,"again":bool(used),"reward":{k:view[k] for k in ("items",)+CURRENCIES}}

# ---------- vouchers ----------
def normal_code(code):
    if not isinstance(code,str) or len(code)>60: fail(400,"Invalid code")
    code=re.sub(r"[\s-]+","-",code.strip().upper())
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9-]{2,39}",code): fail(400,"Invalid code")
    return code

def random_code(prefix=""):
    alphabet="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # without 0/O and 1/I
    body="-".join("".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3))
    return (prefix+"-" if prefix else "")+body

def create_vouchers(db,body,admin_name,now):
    """One code of your choice, or a batch of random single-use codes."""
    reward=contents(body)
    if not reward["items"] and not any(reward[c] for c in CURRENCIES): fail(400,"The voucher is empty")
    title=_text(body.get("title",""),"title",60,True)
    expires=_number(body.get("expires",0),"expires",0,4_102_444_800)
    if expires and expires<=now: fail(400,"The expiry date is in the past")
    count=_number(body.get("count",1),"count",1,500)
    max_uses=_number(body.get("max_uses",1),"max_uses",0,1_000_000)
    wanted=body.get("code","")
    if not isinstance(wanted,str): fail(400,"Invalid code")
    if count>1:
        prefix=re.sub(r"[^A-Z0-9]","",wanted.upper())[:12]
        codes=set()
        while len(codes)<count: codes.add(random_code(prefix))
        codes=sorted(codes)
    else: codes=[normal_code(wanted) if wanted.strip() else random_code()]
    batch=secrets.token_hex(4)
    for code in codes:
        if db.execute("SELECT 1 FROM vouchers WHERE code=?",(code,)).fetchone(): fail(409,"Code already exists")
        db.execute("INSERT INTO vouchers(code,title,items,coins,crystals,scrap,max_uses,expires,batch,created,created_by) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (code,title,json.dumps(reward["items"]),reward["coins"],reward["crystals"],reward["scrap"],max_uses,expires,batch,now,admin_name))
    return codes

def voucher_view(row):
    result={k:row[k] for k in ("code","title","coins","crystals","scrap","max_uses","uses","expires","batch","created","created_by")}
    result["items"]=json.loads(row["items"]); result["active"]=bool(row["active"])
    return result

def redeem(db,pid,code,now):
    """Puts the contents into the player's inbox."""
    code=normal_code(code)
    row=db.execute("SELECT * FROM vouchers WHERE code=?",(code,)).fetchone()
    if not row or not row["active"]: fail(404,"Code not found")
    if row["expires"] and row["expires"]<=now: fail(410,"This code has expired")
    if db.execute("SELECT 1 FROM voucher_uses WHERE code=? AND player=?",(code,pid)).fetchone(): fail(409,"You already used this code")
    if row["max_uses"] and row["uses"]>=row["max_uses"]: fail(410,"This code has been used up")
    db.execute("UPDATE vouchers SET uses=uses+1 WHERE code=?",(code,))
    db.execute("INSERT INTO voucher_uses(code,player,at) VALUES(?,?,?)",(code,pid,now))
    view=voucher_view(row)
    gift=add_gift(db,pid,row["title"],row["title"],now,view,source="code:"+code)
    return {"ok":True,"gift":gift,"title":row["title"],"reward":{k:view[k] for k in ("items",)+CURRENCIES}}
