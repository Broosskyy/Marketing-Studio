"""Fills a LOCAL test server with demo data for screenshots and trying things out.
  python3 server.py --db /tmp/demo.sqlite3 --port 8787 --test-payments &
  DESTROY_ADMIN_PASSWORD=... python3 dev/seed_demo.py
Never run it against a real server: it creates accounts with a known password."""
import json,os,random,sys,time,urllib.request,urllib.error
B=os.getenv("DESTROY_URL","http://127.0.0.1:8787")
if not B.startswith(("http://127.0.0.1:","http://localhost:")): sys.exit("Only for a local test server")
random.seed(7)
def call(path,body=None,token=""):
    r=urllib.request.Request(B+path,data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+token})
    try: return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: return {"error":e.code,"body":e.read().decode()}
def must(path,body=None,token=""):
    answer=call(path,body,token)
    if "error" in answer: sys.exit("%s: %s" % (path,answer))
    return answer
now=int(time.time())
adm=must("/admin/api/login",{"name":os.getenv("DESTROY_ADMIN_NAME","chef"),"password":os.getenv("DESTROY_ADMIN_PASSWORD","")})["token"]
admin=lambda path,body: must("/admin/api/"+path,body,adm)
admin("config",{"changes":{"shop_enabled":True,"ads_enabled":True,"news_de":"Beta startet am 24.12.!","news_en":"Beta starts on 24 December!","url_web":"https://example.com/spiel","latest_version":"1.0.0-beta.3"}})
names=["Mia_Blast","Ben_Crusher","Lea_Wrecker","Noah_Titan","Emma_Boom","Paul_Smash","Lina_Laser","Finn_Rocket"]
toks={}
for n in names:
    toks[n]=must("/register",{"name":n,"password":"demo-password-1"})["token"]
    must("/save",{"data":{"version":1,"coins":random.randint(100,9000),"eater_best":random.randint(1000,90000),"eater_wins":random.randint(0,40),"language":"de"},"base_rev":0,"device":"Pixel 8"},toks[n])
    must("/scores",{"board":"score_week","value":random.randint(12000,98000)},toks[n]); must("/scores",{"board":"endless_day","value":random.randint(4,24)},toks[n])
ids={n:must("/me",None,t)["player"]["id"] for n,t in toks.items()}
for n in names[:3]:
    o=must("/shop/order",{"product":"supporter_pack"},toks[n]); must("/shop/test/complete",{"order":o["order"]},toks[n])
must("/shop/order",{"product":"skin_neon"},toks[names[4]])
for i,n in enumerate(names[:6]):
    for k in range(i%3+1): must("/ads/reward",{"placement":"revive" if k%2 else "double_coins","event":"evt_%s_%d_xxxxxxxx"%(n,k)},toks[n])
admin("product/save",{"create":True,"id":"winter_paket","title_de":"Winterpaket","title_en":"Winter pack","text_de":"Frost-Mech, Eissplitter und Eisring.","text_en":"Frost mech, ice shards and ice ring.","pay":"eur","price":299,"items":["mech_frost","blast_frost","aura_ice"],"badge":"limited","sort":5,"active":True,"ends":now+14*86400})
admin("product/save",{"create":True,"id":"glutkiste","title_de":"Glutkiste","title_en":"Ember crate","pay":"coins","price":15000,"items":["aura_ember"],"scrap":50,"per_player":1,"sort":6,"active":True,"badge":"new"})
admin("product/save",{"create":True,"id":"tagesgruss","title_de":"Willkommen","title_en":"Welcome","pay":"free","coins":500,"crystals":5,"sort":1,"active":True})
admin("voucher/create",{"code":"BETA2026","title":"Danke fürs Testen","coins":2000,"items":["beam_gold"],"max_uses":0})
admin("voucher/create",{"code":"XMAS","title":"Weihnachtsüberraschung","crystals":10,"count":20,"expires":now+20*86400})
must("/voucher/redeem",{"code":"BETA2026"},toks[names[0]])
admin("gift/send",{"everyone":True,"title_de":"Willkommen in der Beta","title_en":"Welcome to the beta","text_de":"Danke, dass du dabei bist. Hier ist ein kleiner Startbonus.","text_en":"Thanks for joining. Here is a small starting bonus.","coins":1000,"crystals":5})
admin("gift/send",{"player":ids[names[0]],"title_de":"Für deine Fehlermeldung","title_en":"For your bug report","text_de":"Super beobachtet!","text_en":"Well spotted!","items":["blast_plasma"]})
admin("event/save",{"title_de":"Münzwochenende","title_en":"Coin weekend","text_de":"Mehr Münzen in jedem World-Eater-Lauf.","text_en":"More coins in every World Eater run.","starts":now-3600,"ends":now+3*86400,"coin_bonus":50})
g=must("/guild/create",{"name":"Abrissbirnen"},toks[names[0]])["guild_id"]
must("/guild/settings",{"about":"Wir reißen alles ab. Weltboss jeden Abend.","approval":True},toks[names[0]])
must("/guild/join",{"id":g},toks[names[1]]); must("/guild/accept",{"player":ids[names[1]]},toks[names[0]])
must("/guild/join",{"id":g},toks[names[2]])
must("/guild/create",{"name":"Schrottritter"},toks[names[5]])
must("/guild/post",{"text":"Heute um 20 Uhr Weltboss, wer ist dabei?"},toks[names[1]]); must("/guild/post",{"text":"Ich! Bringe Kristalle mit."},toks[names[0]])
for n in names[1:4]: must("/friends/request",{"player":ids[n]},toks[names[0]])
must("/friends/accept",{"player":ids[names[0]]},toks[names[1]])
must("/friends/request",{"player":ids[names[0]]},toks[names[4]])
must("/worldboss/hit",{"damage":42000},toks[names[0]]); must("/worldboss/hit",{"damage":38000},toks[names[1]]); must("/worldboss/hit",{"damage":18000},toks[names[2]])
t=must("/support/new",{"topic":"bug","subject":"Musik spielt nicht","text":"Seit dem Update höre ich keine Musik mehr. Handy: Pixel 8."},toks[names[0]])["ticket"]
admin("ticket/reply",{"id":t,"text":"Danke für die Meldung! Schau bitte in den Einstellungen, ob „Musik“ auf 0 steht."})
must("/support/new",{"topic":"purchase","subject":"Frage zum Winterpaket","text":"Bleibt der Frost-Mech nach dem Event?"},toks[names[3]])
post=must("/guild/home",None,toks[names[0]])["posts"][1]["id"]
must("/report",{"kind":"post","target":post,"reason":"spam","text":"Nur ein Test"},toks[names[0]]); must("/report",{"kind":"player","target":ids[names[3]],"reason":"cheating"},toks[names[1]])
admin("player/ban",{"id":ids[names[7]],"reason":"Weltboss-Schaden manipuliert"})
print("seeded")
