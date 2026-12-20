"""Fills a LOCAL test server with demo players, saves, test purchases and ad rewards.
Usage: DESTROY_ADMIN_PASSWORD=... python3 dev/seed_demo.py  (server started with --test-payments)
Never run this against a real server."""
import json,urllib.request,random,sys,time
import os
B=os.getenv("DESTROY_URL","http://127.0.0.1:8787")
def call(p,b=None,t=""):
    r=urllib.request.Request(B+p,data=None if b is None else json.dumps(b).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+t})
    try:
        with urllib.request.urlopen(r) as x: return json.loads(x.read())
    except urllib.error.HTTPError as e: return {"error":e.code,"body":e.read().decode()}
adm=call("/admin/api/login",{"name":os.getenv("DESTROY_ADMIN_NAME","chef"),"password":os.getenv("DESTROY_ADMIN_PASSWORD","")})["token"]
print(call("/admin/api/config",{"changes":{"shop_enabled":True,"ads_enabled":True,"news_de":"Beta startet am 24.12.!"}},adm).get("error"))
names=["Mia_Blast","Ben_Crusher","Lea_Wrecker","Noah_Titan","Emma_Boom","Paul_Smash","Lina_Laser","Finn_Rocket"]
toks={}
for n in names:
    toks[n]=call("/register",{"name":n,"password":"demo-password-1"})["token"]
    call("/save",{"data":{"version":1,"coins":random.randint(100,9000),"eater_best":random.randint(1000,90000),"eater_wins":random.randint(0,40),"language":"de"},"base_rev":0,"device":"Pixel 8"},toks[n])
for n in names[:3]:
    o=call("/shop/order",{"product":"supporter_pack"},toks[n]); call("/shop/test/complete",{"order":o["order"]},toks[n])
o=call("/shop/order",{"product":"skin_neon"},toks[names[4]])
for i,n in enumerate(names[:6]):
    for k in range(i%3+1): call("/ads/reward",{"placement":"revive" if k%2 else "double_coins","event":"evt_%s_%d_xxxxxxxx"%(n,k)},toks[n])
g=call("/guild/create",{"name":"Abrissbirnen"},toks[names[0]])["guild_id"]; call("/guild/join",{"id":g},toks[names[1]])
call("/worldboss/hit",{"damage":42000},toks[names[0]]); call("/worldboss/hit",{"damage":18000},toks[names[2]])
call("/admin/api/player/ban",{"id":4,"reason":"Weltboss-Schaden manipuliert"},adm)
print("seeded")
