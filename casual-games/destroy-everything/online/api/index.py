"""Vercel entry point: the same server as server.py, as a WSGI app on Postgres.

Settings (Vercel project, Environment Variables):
  DATABASE_URL / POSTGRES_URL   Postgres connection (set automatically by the Neon integration)
  DESTROY_ORIGINS               allowed game origins, comma separated (e.g. https://your-game.vercel.app)
  DESTROY_ADMIN_REMOTE=1        serve the admin dashboard at /admin (Vercel always uses HTTPS)
  DESTROY_REQUIRE_TOTP=1        admins must use an authenticator app (recommended)
Test payments are always off here. Live arenas need the dedicated server (server.py)."""
import os
import sys

sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db as dbx
import server

def _create():
    url=dbx.database_url()
    if not url: raise RuntimeError("DATABASE_URL (Postgres) is not set")
    game=server.Game(url,test_payments=False,realtime=False)
    origins={x.strip() for x in os.getenv("DESTROY_ORIGINS","").split(",") if x.strip()}
    return server.wsgi_app(game,origins,os.getenv("DESTROY_ADMIN_REMOTE","")=="1")

app=_create()
