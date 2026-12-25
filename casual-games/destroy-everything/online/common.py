"""Shared helpers for the Destroy Everything server (no dependencies)."""
import hashlib
import secrets
import threading

class APIError(Exception):
    def __init__(self,status,message):
        super().__init__(message)
        self.status,self.message=status,message

def fail(status,message):
    raise APIError(status,message)

# One check takes 16 MB for a moment. Many at once would need more memory than a small server has.
_hashing=threading.BoundedSemaphore(4)
def password_hash(password,salt=None):
    salt=secrets.token_hex(16) if salt is None else salt
    with _hashing: return salt+":"+hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()

def password_ok(stored,password):
    import hmac
    return hmac.compare_digest(stored,password_hash(password,stored.split(":")[0]))

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def valid_password(value):
    return isinstance(value,str) and 10<=len(value)<=128

def day_of(now):
    return int(now//86400)
