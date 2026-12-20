"""Test database: SQLite in a temp folder, or Postgres when DESTROY_TEST_DATABASE_URL is set.
Postgres mode wipes that database before each use, so never point it at real data."""
import os
import db as dbx

def target(folder,name):
    url=os.getenv("DESTROY_TEST_DATABASE_URL","")
    if not url: return os.path.join(folder,name)
    dbx.reset_postgres(url)
    return url
