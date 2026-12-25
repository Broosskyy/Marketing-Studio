"""Database access for SQLite (local file) and PostgreSQL (hosted, e.g. Vercel + Neon).

The game code writes SQLite-style SQL ("?" placeholders, INSERT OR IGNORE). For Postgres the
statements are translated here, rows behave like sqlite3.Row (index and column name), and
sums come back as int instead of Decimal.
"""
import contextlib
import decimal
import os
import re
import sqlite3
import threading
import time

# Tables whose INSERT should report the new id (sqlite: cursor.lastrowid).
ID_TABLES = {"players","guilds","matches","lobbies","world_boss_hits","admins","audit","saves","gifts","tickets","ticket_messages","reports","guild_posts","events"}

def database_url():
    for key in ("DESTROY_DATABASE_URL","DATABASE_URL","POSTGRES_URL"):
        value=os.getenv(key,"")
        if value.startswith(("postgres://","postgresql://")): return value
    return ""

def is_postgres(target):
    return isinstance(target,str) and target.startswith(("postgres://","postgresql://"))

class Row(tuple):
    """Tuple with column names, like sqlite3.Row: row[0], row["name"], dict(row)."""
    def __new__(cls,names,values):
        row=tuple.__new__(cls,values)
        row._names=names
        return row
    def keys(self): return list(self._names)
    def __getitem__(self,key):
        if isinstance(key,str):
            try: key=self._names.index(key)
            except ValueError: raise IndexError("No column "+key) from None
        return tuple.__getitem__(self,key)

def _value(v):
    if isinstance(v,decimal.Decimal): return int(v) if v==v.to_integral_value() else float(v)
    return v

def _row_factory(cursor):
    names=tuple(c.name for c in cursor.description) if cursor.description else ()
    return lambda values: Row(names,[_value(v) for v in values])

_INSERT=re.compile(r"^\s*INSERT\s+(OR\s+IGNORE\s+)?INTO\s+(\w+)",re.I)

def translate(sql):
    """SQLite statement -> (Postgres statement, wants_id)."""
    match=_INSERT.match(sql)
    ignore=bool(match and match.group(1))
    sql=sql.replace("%","%%").replace("?","%s")
    if ignore:
        sql=re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO","INSERT INTO",sql,count=1,flags=re.I)+" ON CONFLICT DO NOTHING"
    wants_id=bool(match) and match.group(2).lower() in ID_TABLES and "RETURNING" not in sql.upper()
    if wants_id: sql+=" RETURNING id"
    return sql,wants_id

class _Cursor:
    def __init__(self,cursor,last_id=None):
        self._cursor,self.lastrowid=cursor,last_id
    @property
    def rowcount(self): return self._cursor.rowcount
    def fetchone(self): return self._cursor.fetchone()
    def fetchall(self): return self._cursor.fetchall()
    def __iter__(self): return iter(self._cursor.fetchall())

class PgConnection:
    postgres=True
    def __init__(self,url):
        import psycopg
        # prepare_threshold=None: works behind poolers in transaction mode (Neon, PgBouncer).
        self._conn=psycopg.connect(url,row_factory=_row_factory,prepare_threshold=None,connect_timeout=8)
    def execute(self,sql,params=()):
        text,wants_id=translate(sql)
        cursor=self._conn.execute(text,tuple(params))
        last_id=None
        if wants_id:
            row=cursor.fetchone()
            last_id=row[0] if row else None
        return _Cursor(cursor,last_id)
    def executescript(self,script):
        for statement in [s.strip() for s in script.split(";") if s.strip()]:
            self._conn.execute(statement)
    def commit(self): self._conn.commit()
    def rollback(self): self._conn.rollback()
    def close(self): self._conn.close()
    def idle(self):
        """Nothing open, nothing broken."""
        return not self._conn.closed and self._conn.info.transaction_status.name=="IDLE"

def lock_writes(db,method):
    """SQLite serialises writers with BEGIN IMMEDIATE; Postgres gets one advisory lock per write request."""
    if getattr(db,"postgres",False):
        if method=="POST": db.execute("SELECT pg_advisory_xact_lock(4242)")
    else:
        db.execute("BEGIN IMMEDIATE" if method=="POST" else "BEGIN")

# After a restart hundreds of players come back in the same second. Postgres refuses connections beyond its
# limit (100 by default), so they wait here for each other. Never open a second connection inside a first one.
PLACES=threading.BoundedSemaphore(int(os.getenv("DESTROY_DB_CONNECTIONS","40")))

@contextlib.contextmanager
def _place(target):
    if not is_postgres(target):
        yield
        return
    if not PLACES.acquire(timeout=15):
        import psycopg
        raise psycopg.OperationalError("no free database connection")
    try: yield
    finally: PLACES.release()

@contextlib.contextmanager
def connect(target):
    """Commit on success, roll back on error, always close."""
    with _place(target),_connect(target) as db: yield db

# Opening a connection costs a small database more than most requests. A permanently running server keeps some.
KEEP=int(os.getenv("DESTROY_DB_KEEP","0"))
KEEP_SECONDS=300
_kept=[]            # (target, connection, since)
_kept_lock=threading.Lock()

def _take_kept(target):
    while True:
        with _kept_lock:
            found=next((k for k in reversed(_kept) if k[0]==target),None)
            if not found: return None
            _kept.remove(found)
        _target,db,since=found
        try:
            # The database may have been restarted since then.
            if time.monotonic()-since<KEEP_SECONDS:
                db.execute("SELECT 1")
                return db
        except errors(): pass
        with contextlib.suppress(*errors()): db.close()

def _give_back(target,db):
    """True if the connection is clean and was kept."""
    if not KEEP or not getattr(db,"postgres",False) or not db.idle(): return False
    with _kept_lock:
        if len(_kept)>=KEEP: return False
        _kept.append((target,db,time.monotonic()))
        return True

@contextlib.contextmanager
def _connect(target):
    if is_postgres(target):
        db=(_take_kept(target) if KEEP else None) or PgConnection(target)
    else:
        db=sqlite3.connect(target,timeout=10)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    except BaseException as error:
        # Errors marked commit=True (e.g. a counted failed login) keep their writes.
        if getattr(error,"commit",False): db.commit()
        else: db.rollback()
        raise
    finally:
        if not _give_back(target,db): db.close()

def schema(script,postgres):
    """One schema text for both: SQLite types become Postgres types."""
    if not postgres: return script
    script=re.sub(r"PRAGMA[^;]*;","",script)
    script=re.sub(r"\bid INTEGER PRIMARY KEY\b","id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY",script)
    script=re.sub(r"\bTEXT NOT NULL COLLATE NOCASE\b","CITEXT NOT NULL",script)
    return "CREATE EXTENSION IF NOT EXISTS citext;\n"+script

def add_column(db,table,column,declaration):
    if getattr(db,"postgres",False):
        db.execute("ALTER TABLE %s ADD COLUMN IF NOT EXISTS %s %s" % (table,column,declaration))
    elif column not in {r[1] for r in db.execute("PRAGMA table_info(%s)" % table)}:
        db.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table,column,declaration))

def errors():
    """Exception types that mean 'database unavailable'."""
    kinds=[sqlite3.Error]
    try:
        import psycopg
        kinds.append(psycopg.Error)
    except ImportError:
        pass
    return tuple(kinds)

def reset_postgres(url):
    """Tests only: drop everything in the public schema."""
    import psycopg
    with psycopg.connect(url,autocommit=True) as conn:
        conn.execute("DROP SCHEMA IF EXISTS public CASCADE")
        conn.execute("CREATE SCHEMA public")
