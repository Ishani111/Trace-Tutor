import os, psycopg
from psycopg.rows import dict_row
from content import CONCEPTS

SCHEMA = """
CREATE TABLE IF NOT EXISTS concepts(id text PRIMARY KEY, name text, notes text);
CREATE TABLE IF NOT EXISTS mastery(student text, concept text REFERENCES concepts,
  score real DEFAULT 0, interval_days int DEFAULT 0, due date DEFAULT current_date,
  PRIMARY KEY(student, concept));
CREATE TABLE IF NOT EXISTS attempts(id serial PRIMARY KEY, student text, exercise text,
  passed bool, mistake text, at timestamptz DEFAULT now());
CREATE TABLE IF NOT EXISTS hints(student text, exercise text, level int,
  PRIMARY KEY(student, exercise));
"""

def q(sql, *args):
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as c:
        cur = c.execute(sql, args or None)
        return cur.fetchall() if cur.description else []

def init():
    q(SCHEMA)
    for c in CONCEPTS:
        q("INSERT INTO concepts VALUES(%s,%s,%s) ON CONFLICT DO NOTHING", *c)
