"""Who is asking, and how often? For the permanently running server (server.py); Vercel has its own gate.

Behind a TLS front (Caddy, nginx) every connection comes from the front, often from this very machine. Taking that
address for the visitor would open the local-only dashboard to everybody and count all players as one."""
import ipaddress
import threading
import time

LOCAL=("127.0.0.1","::1","::ffff:127.0.0.1")
FRONT_HEADERS=("X-Forwarded-For","Forwarded","X-Real-Ip","Via")
# Many phones share one address (mobile networks), so the limits are far above what one player needs.
ANY=(80.0,400)            # requests per second, and how many at once
PASSWORD=(0.5,30)         # these cost the server real work: 30 per minute
PASSWORD_PATHS=("/login","/register","/recover","/auth/google","/admin/api/login")

RENDER="render"

def visitor(peer,headers,behind_proxy):
    """The address of whoever is asking. Only the entry added by our own front counts; the rest can be made up.
    behind_proxy: False, True (Caddy, nginx: last entry of X-Forwarded-For) or RENDER."""
    if behind_proxy==RENDER:
        # Render puts its own machines at the end of X-Forwarded-For and leaves in what the visitor made up. Every
        # public request passes Cloudflare, which overwrites this header. Nobody out there is "this machine".
        given=headers.get_all("CF-Connecting-IP") or []
        try: ip=ipaddress.ip_address(given[0].strip()) if len(given)==1 else None
        except ValueError: ip=None
        ip=getattr(ip,"ipv4_mapped",None) or ip
        return "unknown" if ip is None or ip.is_loopback or ip.is_unspecified else str(ip)
    if behind_proxy:
        passed=",".join(headers.get_all("X-Forwarded-For") or []).split(",")[-1].strip()
        if not passed: return peer
        try: return str(ipaddress.ip_address(passed))
        except ValueError: return "unknown"
    # A front that was not announced: never mistake it for somebody at this machine.
    if peer in LOCAL and any(headers.get(name) for name in FRONT_HEADERS): return "unknown"
    return peer

def group(address):
    """One household or line: a whole /64 for IPv6, because everybody there has billions of addresses."""
    try: ip=ipaddress.ip_address(address)
    except ValueError: return address
    if ip.version==4: return str(ip)
    if ip.ipv4_mapped: return str(ip.ipv4_mapped)
    return str(ipaddress.ip_network((ip,64),strict=False))

class Gate:
    """Counts requests per address, in memory only: nothing about visitors is written down."""
    def __init__(self,clock=time.monotonic):
        self.clock=clock
        self.lock=threading.Lock()
        self.seen={}
    def _take(self,key,rate,burst):
        now=self.clock()
        left,at=self.seen.get(key,(burst,now))
        left=min(burst,left+(now-at)*rate)
        self.seen[key]=(left-1 if left>=1 else left,now)
        return 0 if left>=1 else int((1-left)/rate)+1
    def wait(self,address,path):
        """0: go ahead. Otherwise the seconds until the next try."""
        if address in LOCAL: return 0
        key=group(address)
        with self.lock:
            if len(self.seen)>20000:
                now=self.clock()
                self.seen={k:v for k,v in self.seen.items() if now-v[1]<120}
            return self._take(key,*ANY) or (self._take(key+" p",*PASSWORD) if path in PASSWORD_PATHS else 0)
