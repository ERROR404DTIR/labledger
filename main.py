#!/usr/bin/env python3
"""A structured experiment notebook backed by SQLite."""
import argparse,sqlite3,sys
from pathlib import Path
from datetime import datetime,timezone

def connect(path):
 db=sqlite3.connect(path); db.row_factory=sqlite3.Row
 db.executescript("""CREATE TABLE IF NOT EXISTS experiments(id INTEGER PRIMARY KEY,title TEXT NOT NULL,created TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY,experiment_id INTEGER NOT NULL REFERENCES experiments(id),at TEXT NOT NULL,kind TEXT NOT NULL,value TEXT NOT NULL,unit TEXT NOT NULL,note TEXT NOT NULL DEFAULT '');""")
 db.execute("PRAGMA foreign_keys=ON"); return db

def new_experiment(db,title):
 if not title.strip(): raise ValueError("title cannot be empty")
 cur=db.execute("INSERT INTO experiments(title,created) VALUES(?,?)",(title.strip(),datetime.now(timezone.utc).isoformat())); db.commit(); return cur.lastrowid

def log_entry(db,eid,kind,value,unit="",note="",at=None):
 if not db.execute("SELECT 1 FROM experiments WHERE id=?",(eid,)).fetchone(): raise ValueError("experiment not found")
 if not kind.strip() or not str(value).strip(): raise ValueError("kind and value are required")
 cur=db.execute("INSERT INTO entries(experiment_id,at,kind,value,unit,note) VALUES(?,?,?,?,?,?)",(eid,at or datetime.now(timezone.utc).isoformat(),kind.strip(),str(value),unit.strip(),note.strip())); db.commit(); return cur.lastrowid

def export_markdown(db,eid):
 exp=db.execute("SELECT * FROM experiments WHERE id=?",(eid,)).fetchone()
 if not exp: raise ValueError("experiment not found")
 lines=[f"# {exp['title']}","",f"Created: {exp['created']}","","| Timestamp | Kind | Value | Unit | Note |","|---|---|---:|---|---|"]
 for r in db.execute("SELECT * FROM entries WHERE experiment_id=? ORDER BY at,id",(eid,)):
  cells=[r["at"],r["kind"],r["value"],r["unit"],r["note"]]
  lines.append("| "+" | ".join(str(x).replace("|","\\|").replace("\n"," ") for x in cells)+" |")
 return "\n".join(lines)+"\n"

def self_test():
 import tempfile
 with tempfile.TemporaryDirectory() as d:
  db=connect(Path(d)/"lab.db"); eid=new_experiment(db,"Thermal test")
  log_entry(db,eid,"temperature","42.5","C","steady",at="2026-01-01T00:00:00+00:00")
  md=export_markdown(db,eid); assert "Thermal test" in md and "42.5" in md and "steady" in md
  try: log_entry(db,999,"x",1)
  except ValueError: pass
  else: raise AssertionError("unknown experiment accepted")
  db.close()
 print("LabLedger self-test: OK")

def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--db",default="labledger.db"); p.add_argument("--self-test",action="store_true"); s=p.add_subparsers(dest="cmd")
 n=s.add_parser("new"); n.add_argument("title")
 l=s.add_parser("log"); l.add_argument("id",type=int); l.add_argument("kind"); l.add_argument("value"); l.add_argument("--unit",default=""); l.add_argument("--note",default="")
 q=s.add_parser("list"); q.add_argument("id",type=int)
 e=s.add_parser("export"); e.add_argument("id",type=int); e.add_argument("--output",type=Path,required=True)
 x=p.parse_args()
 if x.self_test: self_test(); return 0
 if not x.cmd: p.print_help(); return 2
 try:
  db=connect(x.db)
  if x.cmd=="new": print(new_experiment(db,x.title))
  elif x.cmd=="log": print("entry",log_entry(db,x.id,x.kind,x.value,x.unit,x.note))
  elif x.cmd=="list":
   for r in db.execute("SELECT * FROM entries WHERE experiment_id=? ORDER BY at",(x.id,)): print(f"{r['at']} {r['kind']}: {r['value']} {r['unit']} {r['note']}")
  elif x.cmd=="export": x.output.write_text(export_markdown(db,x.id),encoding="utf-8"); print(x.output)
  db.close(); return 0
 except (ValueError,OSError,sqlite3.Error) as exc: print(f"error: {exc}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
