"""Figures for the dashboard: growth, returning players, income, the state of the server.
Only counts what is in the database; nothing is estimated."""
import os
import platform
import time
import services
import store
from common import fail,day_of

STARTED=time.time()
SPANS=(7,30,90)
RETURN_DAYS=(1,7,30)
TABLES=("players","saves","orders","activity","matches","tickets","audit")
MONEY="provider='google' AND currency='EUR'"
PAID_DAY="COALESCE(completed,created)/86400"

def _days(db,sql,first,last,*more):
    found={r[0]:r[1] for r in db.execute(sql,(first,last)+more)}
    return [{"day":d,"date":time.strftime("%d.%m.",time.gmtime(d*86400)),"value":found.get(d) or 0} for d in range(first,last+1)]

def stats(db,span,now):
    if span not in SPANS: fail(400,"days: 7, 30 or 90")
    today=day_of(now)
    one=lambda sql,*a: db.execute(sql,a).fetchone()[0] or 0
    def totals(first,last):
        paid="SELECT %s FROM orders WHERE "+MONEY+" AND status='paid' AND "+PAID_DAY+" BETWEEN ? AND ?"
        return {
            "new":one("SELECT COUNT(*) FROM players WHERE created/86400 BETWEEN ? AND ?",first,last),
            "active":one("SELECT COUNT(DISTINCT player) FROM activity WHERE day BETWEEN ? AND ?",first,last),
            "income_cents":one(paid % "SUM(price_cents)",first,last),
            "orders":one(paid % "COUNT(*)",first,last),
            "buyers":one(paid % "COUNT(DISTINCT player)",first,last),
            "refunded":one("SELECT COUNT(*) FROM orders WHERE "+MONEY+" AND status='refunded' AND refunded/86400 BETWEEN ? AND ?",first,last)}
    first=today-span+1
    names={p["id"]:p["title_de"] for p in store.products(db)}
    sold=db.execute("SELECT product,currency,COUNT(*) n,SUM(price_cents) total,COUNT(DISTINCT player) buyers FROM orders WHERE status='paid' AND provider NOT IN ('test','google_test') AND "+PAID_DAY+" BETWEEN ? AND ? GROUP BY product,currency ORDER BY n DESC,product LIMIT 40",(first,today)).fetchall()
    back=[]
    for n in RETURN_DAYS:
        # Only players whose n-th day is over; the last `span` such days.
        last=today-n-1
        window=(last-span+1,last)
        base="FROM players p WHERE p.deleted=0 AND p.created/86400 BETWEEN ? AND ?"
        back.append({"day":n,"players":one("SELECT COUNT(*) "+base,*window),
            "returned":one("SELECT COUNT(*) "+base+" AND EXISTS(SELECT 1 FROM activity a WHERE a.player=p.id AND a.day=p.created/86400+?)",*window,n)})
    return {"days":span,"now":totals(first,today),"before":totals(first-span,first-1),
        "series_new":_days(db,"SELECT created/86400 d,COUNT(*) FROM players WHERE created/86400 BETWEEN ? AND ? GROUP BY d",first,today),
        "series_active":_days(db,"SELECT day,COUNT(*) FROM activity WHERE day BETWEEN ? AND ? GROUP BY day",first,today),
        "series_income":_days(db,"SELECT "+PAID_DAY+" d,SUM(price_cents) FROM orders WHERE "+MONEY+" AND status='paid' AND "+PAID_DAY+" BETWEEN ? AND ? GROUP BY d",first,today),
        "returning":back,
        "products":[{"id":r["product"],"title":names.get(r["product"],r["product"]),"currency":r["currency"],"count":r["n"],"total":r["total"] or 0,"buyers":r["buyers"]} for r in sold]}

def month_orders(db,month):
    """Every purchase with real money of one month (UTC) for the books. Player number only, no names."""
    try: start=time.strptime(month,"%Y-%m")
    except (TypeError,ValueError): fail(400,"month: YYYY-MM")
    import calendar
    first=calendar.timegm((start.tm_year,start.tm_mon,1,0,0,0))
    last=calendar.timegm((start.tm_year+start.tm_mon//12,start.tm_mon%12+1,1,0,0,0))
    rows=db.execute("SELECT id,provider_ref,product,price_cents,currency,status,completed,refunded,player FROM orders WHERE "+MONEY+" AND status IN ('paid','refunded') AND ((COALESCE(completed,created)>=? AND COALESCE(completed,created)<?) OR (refunded>=? AND refunded<?)) ORDER BY COALESCE(completed,created),id",(first,last,first,last)).fetchall()
    return {"month":month,"from":first,"to":last,"orders":[dict(r) for r in rows]}

def system(game,db,now):
    from admin_api import backup_age
    one=lambda sql,*a: db.execute(sql,a).fetchone()[0] or 0
    postgres=getattr(db,"postgres",False)
    size=one("SELECT pg_database_size(current_database())") if postgres else one("SELECT page_count*page_size FROM pragma_page_count(),pragma_page_size()")
    started=time.perf_counter()
    db.execute("SELECT COUNT(*) FROM sessions").fetchone()
    age=backup_age(now)
    return {"database":"PostgreSQL" if postgres else "SQLite","database_bytes":size,"database_ms":round((time.perf_counter()-started)*1000,1),
        "rows":{t:one("SELECT COUNT(*) FROM "+t) for t in TABLES},
        "uptime":int(time.time()-STARTED),"python":platform.python_version(),
        "host":"Render" if os.getenv("DESTROY_BEHIND_PROXY","")=="render" else "eigener Server" if os.getenv("DESTROY_BACKUP_DIR") else "lokal",
        "backup_seconds":None if age==float("inf") else int(age),
        "locked":one("SELECT COUNT(*) FROM login_failures WHERE locked_until>?",now),
        "refunds_checked":game.refunds_checked,"live":game.arena.numbers() if game.realtime else None}
