"""Sign in with Google and Google Play purchase checks. Everything is off until it is configured:

  GOOGLE_CLIENT_ID              OAuth web client ID -> "Sign in with Google" on the website
  GOOGLE_PLAY_PACKAGE           e.g. com.broosskyy.destroyeverything
  GOOGLE_PLAY_SERVICE_ACCOUNT   JSON key of a service account with access to the Play Console

Keys only ever live in the server's environment, never in the repository. The signature checks use the
"cryptography" package. Tested with a local stand-in for Google (test_google.py), not with real accounts.
"""
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from common import fail

CERTS_URL = "https://www.googleapis.com/oauth2/v3/certs"
TOKEN_URL = "https://oauth2.googleapis.com/token"
PLAY_URL = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications"
ISSUERS = ("https://accounts.google.com","accounts.google.com")
_certs = {"until":0,"keys":{}}
_access = {"until":0,"token":""}

SCHEMA = """
CREATE TABLE IF NOT EXISTS identities(
 provider TEXT NOT NULL, subject TEXT NOT NULL, player INTEGER NOT NULL REFERENCES players(id),
 created INTEGER NOT NULL, PRIMARY KEY(provider,subject), UNIQUE(provider,player));
"""

def migrate(db):
    import db as dbx
    db.executescript(dbx.schema(SCHEMA,getattr(db,"postgres",False)))

# Hosts that insist on a value get a dash; only something that looks right switches a part on.
def client_id():
    value=os.getenv("GOOGLE_CLIENT_ID","").strip()
    return value if value.endswith(".apps.googleusercontent.com") else ""
def play_ready(): return bool(os.getenv("GOOGLE_PLAY_PACKAGE","").strip() and os.getenv("GOOGLE_PLAY_SERVICE_ACCOUNT","").strip().startswith("{"))

def http(url,data=None,headers=None):
    """One request to Google: (status, headers, parsed JSON)."""
    request=urllib.request.Request(url,data=data,headers=headers or {})
    try:
        with urllib.request.urlopen(request,timeout=6) as answer:
            raw=answer.read(1_000_000)
            return answer.status,answer.headers,json.loads(raw or b"{}")
    except urllib.error.HTTPError as error:
        return error.code,error.headers,{}
    except (OSError,ValueError):
        fail(503,"Google cannot be reached right now")

def _decode(part): return base64.urlsafe_b64decode(part+"="*(-len(part)%4))
def _encode(raw): return base64.urlsafe_b64encode(raw).decode().rstrip("=")

def _google_keys(now,refresh=False):
    if refresh or now>=_certs["until"]:
        status,_headers,body=http(CERTS_URL)
        if status!=200: fail(503,"Google cannot be reached right now")
        _certs.update(until=now+3600,keys={k["kid"]:k for k in body.get("keys",[]) if k.get("kty")=="RSA"})
    return _certs["keys"]

def subject_of(credential,now=None):
    """Checks a Google ID token (signature, issuer, audience, time) and returns the account number.
    Name, picture and e-mail address in the token are ignored and never stored."""
    if not client_id(): fail(501,"Google sign-in is not configured")
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding,rsa
    now=int(time.time()) if now is None else now
    try:
        if not isinstance(credential,str) or len(credential)>4096: raise ValueError
        head,payload,signature=credential.split(".")
        header,claims=json.loads(_decode(head)),json.loads(_decode(payload))
        if header.get("alg")!="RS256": raise ValueError
        keys=_google_keys(now)
        if header.get("kid") not in keys: keys=_google_keys(now,_certs["until"]<now+3540)
        key=keys[header["kid"]]
        public=rsa.RSAPublicNumbers(int.from_bytes(_decode(key["e"]),"big"),int.from_bytes(_decode(key["n"]),"big")).public_key()
        public.verify(_decode(signature),(head+"."+payload).encode(),padding.PKCS1v15(),hashes.SHA256())
        if claims.get("iss") not in ISSUERS or claims.get("aud")!=client_id(): raise ValueError
        if not int(claims["iat"])-300<=now<int(claims["exp"]): raise ValueError
        subject=str(claims["sub"])
        if not 1<=len(subject)<=255: raise ValueError
        return subject
    except (ValueError,KeyError,TypeError,InvalidSignature): fail(401,"Google sign-in could not be verified")

# ---------- Google Play ----------
def account_tag(player):
    """Sent along by the app when buying, so a receipt cannot be used by another account."""
    return hashlib.sha256(("destroy-everything:%d" % player).encode()).hexdigest()

def _access_token(now):
    if now<_access["until"]: return _access["token"]
    from cryptography.hazmat.primitives import hashes,serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    try:
        account=json.loads(os.environ["GOOGLE_PLAY_SERVICE_ACCOUNT"])
        key=serialization.load_pem_private_key(account["private_key"].encode(),None)
        claim=_encode(json.dumps({"alg":"RS256","typ":"JWT"}).encode())+"."+_encode(json.dumps({"iss":account["client_email"],
            "scope":"https://www.googleapis.com/auth/androidpublisher","aud":TOKEN_URL,"iat":now,"exp":now+3600}).encode())
    except (ValueError,KeyError,TypeError): fail(503,"Google Play key is not valid")
    signed=claim+"."+_encode(key.sign(claim.encode(),padding.PKCS1v15(),hashes.SHA256()))
    status,_headers,body=http(TOKEN_URL,urllib.parse.urlencode({"grant_type":"urn:ietf:params:oauth:grant-type:jwt-bearer","assertion":signed}).encode())
    if status!=200 or not body.get("access_token"): fail(503,"Google Play refused the server key")
    _access.update(until=now+int(body.get("expires_in",3600))-120,token=body["access_token"])
    return _access["token"]

def reference(purchase_token): return "play-"+hashlib.sha256(purchase_token.encode()).hexdigest()

def purchase(play_id,purchase_token,player,now=None):
    """Asks Google whether this purchase is real and paid; returns its reference for the order."""
    if not play_ready(): fail(501,"Google Play purchase verification is not configured")
    now=int(time.time()) if now is None else now
    if not isinstance(purchase_token,str) or not 10<=len(purchase_token)<=1500: fail(400,"Invalid purchase")
    quote=lambda value: urllib.parse.quote(value,safe="")
    url="%s/%s/purchases/products/%s/tokens/%s" % (PLAY_URL,quote(os.environ["GOOGLE_PLAY_PACKAGE"].strip()),quote(play_id),quote(purchase_token))
    auth={"Authorization":"Bearer "+_access_token(now)}
    status,_headers,body=http(url,headers=auth)
    if status in (400,404,410): fail(402,"Google Play does not know this purchase")
    if status!=200: fail(503,"Google cannot be reached right now")
    state=body.get("purchaseState",0)
    if state==2: fail(409,"Payment is still pending")
    if state!=0: fail(402,"This purchase was cancelled")
    if body.get("obfuscatedExternalAccountId")!=account_tag(player): fail(403,"This purchase belongs to another account")
    return {"reference":reference(purchase_token),"url":url,"acknowledged":body.get("acknowledgementState")==1,"test":body.get("purchaseType")==0}

def acknowledge(info,now=None):
    """Google refunds purchases that are not confirmed within three days."""
    if info["acknowledged"]: return True
    now=int(time.time()) if now is None else now
    status,_headers,_body=http(info["url"]+":acknowledge",b"{}",{"Authorization":"Bearer "+_access_token(now),"Content-Type":"application/json"})
    return status in (200,204)

def voided(now=None):
    """References of all purchases Google took back in the last 30 days (refund, chargeback, never confirmed)."""
    now=int(time.time()) if now is None else now
    base="%s/%s/purchases/voidedpurchases?maxResults=1000" % (PLAY_URL,urllib.parse.quote(os.environ["GOOGLE_PLAY_PACKAGE"].strip(),safe=""))
    found,following=[],""
    for _page in range(50):
        status,_headers,body=http(base+("&token="+urllib.parse.quote(following,safe="") if following else ""),headers={"Authorization":"Bearer "+_access_token(now)})
        if status!=200: fail(503,"Google does not list refunds (status %d)" % status)
        found+=[reference(v["purchaseToken"]) for v in body.get("voidedPurchases",[]) if v.get("purchaseToken")]
        following=(body.get("tokenPagination") or {}).get("nextPageToken","")
        if not following: break
    return found
