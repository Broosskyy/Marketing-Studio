"""The real server with a stand-in for Google Play, for tools/billing_e2e.gd. Never use it for anything else:
it believes every receipt of the form receipt.<account>.<product>.<number>.

  python3 online/dev/google_server.py --db /tmp/billing.sqlite3 --port 8792
"""
import argparse,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import google_api,server,services

confirmed=set(); refunded=[]
def google(url,data=None,headers=None):
    if "/voidedpurchases?" in url: return 200,{},{"voidedPurchases":[{"purchaseToken":t} for t in refunded]}
    product,receipt=url.split("/purchases/products/")[1].split("/tokens/")
    receipt=receipt.split(":")[0]
    word,account,bought,_number=receipt.split(".")
    if word!="receipt" or bought!=product: return 404,{},{}
    if url.endswith(":acknowledge"): confirmed.add(receipt); return 204,{},{}
    return 200,{},{"purchaseState":0,"acknowledgementState":int(receipt in confirmed),"obfuscatedExternalAccountId":account}

parser=argparse.ArgumentParser()
parser.add_argument("--db",required=True); parser.add_argument("--port",type=int,default=8792)
args=parser.parse_args()
os.environ.update(GOOGLE_PLAY_PACKAGE="com.example.game",GOOGLE_PLAY_SERVICE_ACCOUNT="{}")
google_api.http=google; google_api._access_token=lambda now: "stand-in"
with server.Game(args.db).connect() as db: services.set_config(db,{"shop_enabled":True})
print("Server with a stand-in for Google on http://127.0.0.1:%d" % args.port,flush=True)
server.serve(args.db,"127.0.0.1",args.port,set())
