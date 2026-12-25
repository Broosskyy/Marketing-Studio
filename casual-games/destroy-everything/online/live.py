"""Live connection for the arenas: a small WebSocket server (RFC 6455) on top of the built-in web server.

GET /arena/live upgrades the connection. The first message must carry the session token; it is never part of the
address, so it does not end up in log files. After that the server sends the arena 20 times a second and the player
sends steering. If a player's line is too slow, states are left out instead of piling up."""
import base64
import binascii
import hashlib
import json
import socket
import struct
import threading
import time
import db as dbx

GUID=b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_LINKS=300
MAX_OPEN=MAX_LINKS+60     # with those that have not signed in yet
MAX_PER_ADDRESS=40        # one line must not take all places; many phones can share one address
MAX_MESSAGE=512
MESSAGES_PER_SECOND=60
SIGN_IN_SECONDS=8
SILENCE_SECONDS=20
STUCK_SECONDS=8
CHECK_SESSION_SECONDS=30

class Closed(Exception): pass

_open={}
_open_lock=threading.Lock()

def _count(address,change):
    """False if there are too many connections already, in all or from this address."""
    with _open_lock:
        mine=_open.get(address,0)
        if change>0 and (sum(_open.values())>=MAX_OPEN or (address and mine>=MAX_PER_ADDRESS)): return False
        _open[address]=mine+change
        if not _open[address]: del _open[address]
        return True

def frame(data,opcode=1):
    head=bytes([0x80|opcode])
    if len(data)<126: return head+bytes([len(data)])+data
    if len(data)<65536: return head+b"\x7e"+struct.pack("!H",len(data))+data
    return head+b"\x7f"+struct.pack("!Q",len(data))+data

class Link:
    """One connected player. offer() is called by the arena clock and must never wait."""
    def __init__(self,sock):
        self.pid=None
        self.named=0          # the arena whose names and looks have been sent
        self.told=-1          # what the player saw last: a finished arena, None (no arena) or 0 (a running one)
        self.lock=threading.Lock()
        self.sock=sock
        # The same connection, but writing never waits (reading keeps its time limit).
        self.out=sock.dup()
        self.out.settimeout(0)
        self.pending=b""
        self.stuck_since=0.0
        self.open=True
    def _flush(self):
        while self.pending:
            try: sent=self.out.send(self.pending)
            except (BlockingIOError,InterruptedError):
                now=time.monotonic()
                if not self.stuck_since: self.stuck_since=now
                elif now-self.stuck_since>STUCK_SECONDS: self._drop()
                return False
            except OSError:
                self._drop()
                return False
            self.pending=self.pending[sent:]
            self.stuck_since=0.0
        return True
    def _drop(self):
        self.open=False
        self.pending=b""
        try: self.sock.shutdown(socket.SHUT_RDWR)
        except OSError: pass
    def offer(self,data):
        """The newest state, or nothing (False) if the line is still busy with an older one."""
        with self.lock:
            if not self.open or not self._flush(): return False
            self.pending=frame(data)
            self._flush()
            return True
    def answer(self,data,opcode=1):
        """Small answers are never left out."""
        with self.lock:
            if not self.open: return
            if len(self.pending)>65536: self._drop()
            else:
                self.pending+=frame(data,opcode)
                self._flush()
    def close(self,code=1000,reason=""):
        """Says goodbye. The reading side stays open for a moment (drain), otherwise the reason could get lost."""
        self.answer(struct.pack("!H",code)+reason.encode()[:100],8)
        with self.lock:
            self.open=False
            try: self.sock.shutdown(socket.SHUT_WR)
            except OSError: pass
    def free(self):
        with self.lock:
            self.open=False
            self.out.close()

def read_message(stream,link):
    """One complete text message. Answers pings; raises Closed when the connection ends."""
    while True:
        head=stream.read(2)
        if len(head)<2: raise Closed
        opcode,length=head[0]&15,head[1]&127
        if not head[0]&0x80 or head[0]&0x70 or not head[1]&0x80: raise ValueError
        if length==126:
            more=stream.read(2)
            if len(more)<2: raise Closed
            length=struct.unpack("!H",more)[0]
        elif length==127: raise ValueError
        if length>MAX_MESSAGE: raise ValueError
        mask=stream.read(4)
        data=stream.read(length)
        if len(mask)<4 or len(data)<length: raise Closed
        data=bytes(b^mask[i&3] for i,b in enumerate(data))
        if opcode==8: raise Closed
        if opcode==9: link.answer(data[:125],10)
        elif opcode==1: return data
        elif opcode!=10: raise ValueError

def drain(sock,seconds=2.0):
    """Reads what is still on its way. Closing with unread data would cut the connection before our last words arrive."""
    end=time.monotonic()+seconds
    try:
        while time.monotonic()<end:
            sock.settimeout(max(0.01,end-time.monotonic()))
            if not sock.recv(4096): return
    except OSError: pass

def wants_live(handler):
    return handler.path.split("?")[0]=="/arena/live" and "websocket" in str(handler.headers.get("Upgrade","")).lower()

def serve(handler,game,origins,address=""):
    """Runs in the thread of this connection until it ends. address: who is calling; empty for this machine."""
    def refuse(status):
        handler.send_response(status)
        handler.send_header("Content-Length","0")
        handler.send_header("Connection","close")
        handler.end_headers()
        handler.close_connection=True
    key=str(handler.headers.get("Sec-WebSocket-Key",""))
    try: valid=len(base64.b64decode(key,validate=True))==16
    except (binascii.Error,ValueError): valid=False
    if not valid or str(handler.headers.get("Sec-WebSocket-Version"))!="13": return refuse(400)
    origin,host=handler.headers.get("Origin"),str(handler.headers.get("Host") or "")
    if origin and origin not in origins and origin not in ("http://"+host,"https://"+host): return refuse(403)
    hub=game.arena
    if len(hub.links)>=MAX_LINKS or not _count(address,1): return refuse(503)
    try: _talk(handler,game,hub,key)
    finally: _count(address,-1)

def _talk(handler,game,hub,key):
    from arena import ArenaError
    handler.close_connection=True
    accept=base64.b64encode(hashlib.sha1(key.encode()+GUID).digest()).decode()
    handler.wfile.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n" % accept).encode())
    handler.wfile.flush()
    sock=handler.connection
    sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
    sock.settimeout(SIGN_IN_SECONDS)
    link=Link(sock)
    try:
        hello=json.loads(read_message(handler.rfile,link))
        token=hello.get("token") if isinstance(hello,dict) else None
        pid=game.who(token) if isinstance(token,str) and len(token)<=128 else None
        if pid is None: return link.close(4401,"Sign in required")
        link.pid=pid
        link.answer(json.dumps({"you":pid}).encode())
        with hub.lock: old,hub.links[pid]=hub.links.get(pid),link
        # The same player on a second device or after a lost connection: the newest one counts.
        if old: old.close(4000,"Opened somewhere else")
        sock.settimeout(SILENCE_SECONDS)
        window,count,checked=int(time.monotonic()),0,time.monotonic()
        while link.open:
            message=json.loads(read_message(handler.rfile,link))
            now=time.monotonic()
            if int(now)!=window: window,count=int(now),0
            count+=1
            if count>MESSAGES_PER_SECOND: return link.close(4008,"Too many messages")
            if now-checked>CHECK_SESSION_SECONDS:
                checked=now
                try: gone=game.who(token)!=pid
                except dbx.errors(): gone=False     # the database is busy: no reason to throw anybody out of a fight
                if gone: return link.close(4401,"Sign in required")
            if not isinstance(message,dict): raise ValueError
            if type(message.get("ping")) is int: link.answer(json.dumps({"pong":message["ping"]&0xffffffff}).encode())
            else:
                try: hub.steer(pid,message)
                except ArenaError: pass     # the arena ended a moment ago
    except (Closed,OSError): pass
    except dbx.errors(): link.close(1013,"Try again")
    except (ValueError,RecursionError): link.close(1008,"Invalid message")
    finally:
        with hub.lock:
            if link.pid is not None and hub.links.get(link.pid) is link: del hub.links[link.pid]
        if not link.open: drain(sock)
        link.free()
