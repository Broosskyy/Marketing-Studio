"""Google sign-in and purchase checks against a stand-in: real signatures, but no real Google."""
import json,os,tempfile,unittest
from unittest import mock
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding,rsa
import testdb
import google_api,services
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
        self.calls=[]; self.purchases={}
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
        if url.endswith(":acknowledge"): return 204,{},{}
        found=self.purchases.get(url.rsplit("/",1)[1])
        return (200,{},found) if found else (404,{},{})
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

    def buy(self,token,product="skin_neon"): return self.post("/shop/order",{"product":product},token)
    def test_play_purchase(self):
        token=self.post("/register",{"name":"Paul","password":"correct-password"})["token"]
        other=self.post("/register",{"name":"Olga","password":"correct-password"})["token"]
        shop=self.get("/shop",token)
        self.assertEqual((shop["payments"],shop["test_payments"]),("google",False))
        order=self.buy(token)
        self.assertEqual((order["provider"],order["play_id"]),("google","skin_neon"))
        ask=lambda receipt,who=token,number=None: self.post("/shop/google/verify",{"order":number or order["order"],"purchase_token":receipt},who)
        self.code(402,ask,"receipt-unknown")
        self.purchases["receipt-pending"]={"purchaseState":2}
        self.code(409,ask,"receipt-pending")
        self.purchases["receipt-cancelled"]={"purchaseState":1,"obfuscatedExternalAccountId":shop["account_tag"]}
        self.code(402,ask,"receipt-cancelled")
        self.purchases["receipt-foreign"]={"purchaseState":0,"obfuscatedExternalAccountId":self.get("/shop",other)["account_tag"]}
        self.code(403,ask,"receipt-foreign")
        self.assertEqual(self.get("/shop",token)["owned"],[])
        self.purchases["receipt-good"]={"purchaseState":0,"acknowledgementState":0,"obfuscatedExternalAccountId":shop["account_tag"]}
        self.assertEqual(ask("receipt-good")["owned"],["mech_neon"])
        self.assertTrue(self.calls[-1].endswith(":acknowledge"))
        self.assertEqual(ask("receipt-good")["owned"],["mech_neon"])                     # asking twice changes nothing
        second=self.buy(token,"skin_magma")
        self.code(409,ask,"receipt-good",token,second["order"])                          # one receipt, one order
        self.code(404,ask,"receipt-good",other)
        self.code(403,self.post,"/shop/test/complete",{"order":second["order"]},token)
    def test_off_without_configuration(self):
        with mock.patch.dict(os.environ,{"GOOGLE_CLIENT_ID":"","GOOGLE_PLAY_PACKAGE":""}):
            token=self.post("/register",{"name":"Paul","password":"correct-password"})["token"]
            self.code(501,self.post,"/auth/google",{"credential":self.token()})
            self.code(501,self.post,"/shop/order",{"product":"skin_neon"},token)
            self.code(501,self.post,"/shop/google/verify",{"order":"o_1","purchase_token":"x"*20},token)
            self.assertEqual(self.get("/config")["google_client_id"],"")

if __name__=="__main__": unittest.main()
