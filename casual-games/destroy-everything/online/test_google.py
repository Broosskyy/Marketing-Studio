"""Google sign-in and purchase checks against a stand-in: real signatures, but no real Google."""
import json,os,tempfile,unittest
from unittest import mock
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding,rsa
import testdb
import google_api,services,store
from server import Game,APIError

GOOGLE=rsa.generate_private_key(public_exponent=65537,key_size=2048)
STRANGER=rsa.generate_private_key(public_exponent=65537,key_size=2048)
SERVICE=rsa.generate_private_key(public_exponent=65537,key_size=2048)
CLIENT="1234-demo.apps.googleusercontent.com"
number=lambda n: google_api._encode(n.to_bytes((n.bit_length()+7)//8,"big"))

class GoogleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.now=1_800_000_000
        self.calls=[]; self.purchases={}; self.taken=[]; self.broken=self.refused=False
        account={"client_email":"play@demo.iam","private_key":SERVICE.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()).decode()}
        env={"GOOGLE_CLIENT_ID":CLIENT,"GOOGLE_PLAY_PACKAGE":"com.example.game","GOOGLE_PLAY_SERVICE_ACCOUNT":json.dumps(account)}
        for patch in (mock.patch.dict(os.environ,env),mock.patch.object(google_api,"http",self.fake_google)):
            patch.start(); self.addCleanup(patch.stop)
        google_api._certs.update(until=0,keys={}); google_api._access.update(until=0,token="")
        self.game=Game(testdb.target(self.tmp.name,"test.db"))
        with self.game.connect() as db: services.set_config(db,{"shop_enabled":True})
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body,token=""): return self.game.dispatch("POST",path,body,token,self.now)
    def get(self,path,token=""): return self.game.dispatch("GET",path,token=token,now=self.now)
    def code(self,status,fn,*args):
        with self.assertRaises(APIError) as ctx: fn(*args)
        self.assertEqual(ctx.exception.status,status,ctx.exception.message)
        return ctx.exception
    def fake_google(self,url,data=None,headers=None):
        self.calls.append(url)
        if url==google_api.CERTS_URL:
            public=GOOGLE.public_key().public_numbers()
            return 200,{},{"keys":[{"kid":"k1","kty":"RSA","n":number(public.n),"e":number(public.e)}]}
        if url==google_api.TOKEN_URL:
            from urllib.parse import parse_qs
            head,claims,signature=parse_qs(data.decode())["assertion"][0].split(".")
            SERVICE.public_key().verify(google_api._decode(signature),(head+"."+claims).encode(),padding.PKCS1v15(),hashes.SHA256())
            return 200,{},{"access_token":"demo-access","expires_in":3600}
        self.assertEqual(headers["Authorization"],"Bearer demo-access")
        if url.endswith(":acknowledge"):
            if self.broken: return 500,{},{}
            self.purchases[url.rsplit("/",1)[1].split(":")[0]]["acknowledgementState"]=1; return 204,{},{}
        if "/purchases/voidedpurchases?" in url:
            if self.refused: return 403,{},{}
            page=int(url.split("&token=")[1]) if "&token=" in url else 0
            answer={"voidedPurchases":[{"purchaseToken":t} for t in self.taken[page:page+1]]}
            if page+1<len(self.taken): answer["tokenPagination"]={"nextPageToken":str(page+1)}
            return 200,{},answer
        product,receipt=url.split("/purchases/products/")[1].split("/tokens/")
        found=self.purchases.get(receipt)
        return (200,{},found) if found and found["play_id"]==product else (404,{},{})
    def token(self,sub="1001",key=GOOGLE,head=None,**changes):
        claims=dict({"iss":"https://accounts.google.com","aud":CLIENT,"sub":sub,"iat":self.now-5,"exp":self.now+3000,"email":"private@example.com","name":"Echter Name"},**changes)
        text=google_api._encode(json.dumps(head or {"alg":"RS256","kid":"k1"}).encode())+"."+google_api._encode(json.dumps(claims).encode())
        return text+"."+google_api._encode(key.sign(text.encode(),padding.PKCS1v15(),hashes.SHA256()))

    def test_sign_in_and_first_name(self):
        error=self.code(404,self.post,"/auth/google",{"credential":self.token()})
        self.assertTrue(error.extra["name_required"])
        first=self.post("/auth/google",{"credential":self.token(),"name":"Gina"})
        again=self.post("/auth/google",{"credential":self.token(),"remember":True})
        self.assertEqual(self.get("/me",again["token"])["player"]["name"],"Gina")
        self.assertEqual(self.calls.count(google_api.CERTS_URL),1)                       # keys are cached
        with self.game.connect() as db:                                                  # neither e-mail nor real name is kept
            for table in ("players","identities"):
                self.assertNotIn("private@example.com",json.dumps([dict(r) for r in db.execute("SELECT * FROM "+table)]))
        account=self.get("/account",first["token"])
        self.assertEqual((account["google"],account["has_password"]),(True,False))
        self.code(409,self.post,"/account/google/unlink",{},first["token"])
        self.code(400,self.post,"/account/delete",{},first["token"])
        self.post("/account/delete",{"confirm":"Gina"},first["token"])
        self.code(404,self.post,"/auth/google",{"credential":self.token()})
    def test_forged_tokens_are_refused(self):
        good=self.token(); head,claims,signature=good.split(".")
        none=google_api._encode(b'{"alg":"none","kid":"k1"}')
        for bad in (self.token(key=STRANGER),self.token(aud="someone-else"),self.token(iss="https://evil.example"),self.token(exp=self.now-1),self.token(iat=self.now+900),
            self.token(head={"alg":"RS256","kid":"unknown"}),none+"."+claims+".",head+"."+claims+"x."+signature,"a.b.c","",None,5,"x"*5000):
            self.code(401,self.post,"/auth/google",{"credential":bad,"name":"Evil"})
    def test_link_and_unlink(self):
        token=self.post("/register",{"name":"Paul","password":"correct-password"})["token"]
        self.post("/account/google/link",{"credential":self.token("77")},token)
        self.code(409,self.post,"/account/google/link",{"credential":self.token("78")},token)
        self.assertEqual(self.get("/me",self.post("/auth/google",{"credential":self.token("77")})["token"])["player"]["name"],"Paul")
        self.post("/account/google/unlink",{},token)
        self.code(404,self.post,"/auth/google",{"credential":self.token("77")})

    def join(self,name): return self.post("/register",{"name":name,"password":"correct-password"})["token"]
    def buy(self,token,product="skin_neon"): return self.post("/shop/order",{"product":product},token)
    def verify(self,token,receipt,play_id="skin_neon"): return self.post("/shop/google/verify",{"play_id":play_id,"purchase_token":receipt},token)
    def paid(self,token,receipt,play_id="skin_neon",**more):
        self.purchases[receipt]=dict({"play_id":play_id,"purchaseState":0,"acknowledgementState":0,"obfuscatedExternalAccountId":self.get("/shop",token)["account_tag"]},**more)
    def rows(self,sql,*values):
        with self.game.connect() as db: return [tuple(r) for r in db.execute(sql,values).fetchall()]
    def test_play_purchase(self):
        token,other=self.join("Paul"),self.join("Olga")
        shop=self.get("/shop",token)
        self.assertEqual((shop["payments"],shop["test_payments"]),("google",False))
        order=self.buy(token)
        self.assertEqual((order["provider"],order["play_id"]),("google","skin_neon"))
        self.assertEqual(self.buy(token)["order"],order["order"])                        # looked again: still one order
        self.code(402,self.verify,token,"receipt-unknown")
        self.paid(token,"receipt-pending",purchaseState=2)
        self.code(409,self.verify,token,"receipt-pending")
        self.paid(token,"receipt-cancelled",purchaseState=1)
        self.code(402,self.verify,token,"receipt-cancelled")
        self.paid(other,"receipt-foreign")
        self.code(403,self.verify,token,"receipt-foreign")
        self.assertEqual(self.get("/shop",token)["owned"],[])
        self.paid(token,"receipt-good")
        done=self.verify(token,"receipt-good")
        self.assertEqual((done["order"],done["product"],done["owned"]),(order["order"],"skin_neon",["mech_neon"]))
        self.assertTrue(self.calls[-1].endswith(":acknowledge"))
        self.assertEqual(self.verify(token,"receipt-good"),done)                         # asking twice changes nothing
        self.code(402,self.verify,token,"receipt-good","skin_magma")                     # one receipt, one product
        self.code(403,self.verify,other,"receipt-good")
        self.code(401,self.verify,"","receipt-good")
        self.code(404,self.verify,token,"receipt-good","no_such_thing")
        self.code(400,self.verify,token,None); self.code(400,self.verify,token,"short"); self.code(404,self.verify,token,"receipt-good",None)
        self.code(403,self.post,"/shop/test/complete",{"order":self.buy(token,"skin_magma")["order"]},token)
    def test_paid_is_paid(self):
        """The order got lost, the offer has ended, the shop is closed: whoever paid gets it."""
        token=self.join("Paul")
        self.paid(token,"receipt-late")
        with self.game.connect() as db:
            db.execute("UPDATE products SET active=0 WHERE id='skin_neon'"); services.set_config(db,{"shop_enabled":False})
        self.assertEqual(self.verify(token,"receipt-late")["owned"],["mech_neon"])
        self.assertEqual(self.rows("SELECT product,status,price_cents,provider FROM orders"),[("skin_neon","paid",199,"google")])
    def test_the_buyer_gets_what_was_shown(self):
        token=self.join("Paul"); self.buy(token,"supporter_pack")
        with self.game.connect() as db: db.execute("UPDATE products SET items='[\"mech_founder\"]' WHERE id='supporter_pack'")
        self.paid(token,"receipt-pack","supporter_pack")
        self.assertGreater(len(self.verify(token,"receipt-pack","supporter_pack")["owned"]),1)
    def test_tester_purchases_are_no_income(self):
        token=self.join("Paul"); self.buy(token); self.paid(token,"receipt-test",purchaseType=0)
        self.verify(token,"receipt-test"); self.verify(token,"receipt-test")
        self.assertEqual(self.rows("SELECT provider,status FROM orders"),[("google_test","paid")])
    def test_unconfirmed_purchase_is_confirmed_on_the_next_try(self):
        token=self.join("Paul"); self.paid(token,"receipt-good"); self.broken=True
        first=self.verify(token,"receipt-good")
        self.assertEqual((first["owned"],first["confirmed"]),(["mech_neon"],False))
        self.broken=False; before=len(self.calls); self.assertTrue(self.verify(token,"receipt-good")["confirmed"])
        self.assertTrue(self.calls[-1].endswith(":acknowledge") and len(self.calls)>before)
    def test_refunds_at_google_take_the_look_back(self):
        token,other=self.join("Paul"),self.join("Olga")
        for who,receipt in ((token,"receipt-paul"),(other,"receipt-olga")): self.paid(who,receipt); self.verify(who,receipt)
        self.assertEqual(self.game.check_refunds(self.now),0)
        self.taken=["somebody-else","receipt-paul"]                                      # comes on two pages
        self.assertEqual(self.game.check_refunds(self.now),1)
        self.assertEqual(self.game.check_refunds(self.now),0)
        self.assertEqual((self.get("/shop",token)["owned"],self.get("/shop",other)["owned"]),([],["mech_neon"]))
        self.code(409,self.verify,token,"receipt-paul")                                  # the old receipt is worth nothing now
        self.paid(token,"receipt-again"); self.assertEqual(self.verify(token,"receipt-again")["owned"],["mech_neon"])
        self.assertEqual(self.rows("SELECT admin_name,action FROM audit"),[("Google Play","refund")])
        self.assertEqual(self.game.refunds_checked,self.now)
        self.refused=True; self.code(503,self.game.check_refunds,self.now)
    def test_one_play_id_one_offer(self):
        with self.game.connect() as db:
            entry=store.product(db,"skin_magma")
            self.code(409,store.save_product,db,dict(entry,play_id="skin_neon"),self.now)
            store.save_product(db,entry,self.now)
    def test_off_without_configuration(self):
        with mock.patch.dict(os.environ,{"GOOGLE_CLIENT_ID":"","GOOGLE_PLAY_PACKAGE":""}):
            token=self.post("/register",{"name":"Paul","password":"correct-password"})["token"]
            self.code(501,self.post,"/auth/google",{"credential":self.token()})
            self.code(501,self.post,"/shop/order",{"product":"skin_neon"},token)
            self.code(501,self.post,"/shop/google/verify",{"play_id":"skin_neon","purchase_token":"x"*20},token)
            self.assertEqual(self.get("/config")["google_client_id"],"")
        with mock.patch.dict(os.environ,{"GOOGLE_CLIENT_ID":"-","GOOGLE_PLAY_SERVICE_ACCOUNT":"-"}):      # Render wants some value
            self.assertEqual((google_api.client_id(),google_api.play_ready()),("",False))

if __name__=="__main__": unittest.main()
