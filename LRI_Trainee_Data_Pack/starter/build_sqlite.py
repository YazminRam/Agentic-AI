"""Load the trainee data pack into a local SQLite database (standard library only).

Usage (from the pack root):
    python starter/build_sqlite.py            # creates lri_helpdesk.db next to this README
    python starter/build_sqlite.py out.db

Tables: tickets_inbox, employees, services, resolver_groups, ticket_history,
        knowledge_base, active_incidents, plus empty working tables
        triage_results, approvals and audit_log for your agent to write to.
"""
import csv, json, os, sqlite3, sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
DATA=os.path.join(ROOT,"data")
db_path=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,"lri_helpdesk.db")
if os.path.exists(db_path): os.remove(db_path)
con=sqlite3.connect(db_path)
def load_csv(table,fname):
    with open(os.path.join(DATA,fname),encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    cols=list(rows[0].keys())
    con.execute(f"CREATE TABLE {table} ({', '.join(c+' TEXT' for c in cols)})")
    con.executemany(f"INSERT INTO {table} VALUES ({','.join('?'*len(cols))})",[[r[c] for c in cols] for r in rows])
    return len(rows)
def load_json(table,fname):
    rows=json.load(open(os.path.join(DATA,fname),encoding="utf-8"))
    cols=list(rows[0].keys())
    con.execute(f"CREATE TABLE {table} ({', '.join(c+' TEXT' for c in cols)})")
    con.executemany(f"INSERT INTO {table} VALUES ({','.join('?'*len(cols))})",
        [[json.dumps(r[c]) if isinstance(r[c],(list,dict,bool)) else r[c] for c in cols] for r in rows])
    return len(rows)
counts={
 "tickets_inbox":load_csv("tickets_inbox","tickets_inbox.csv"),
 "employees":load_csv("employees","employees.csv"),
 "services":load_csv("services","services.csv"),
 "resolver_groups":load_csv("resolver_groups","resolver_groups.csv"),
 "ticket_history":load_csv("ticket_history","ticket_history.csv"),
 "knowledge_base":load_json("knowledge_base","knowledge_base.json"),
 "active_incidents":load_json("active_incidents","active_incidents.json"),
}
con.executescript("""
CREATE TABLE triage_results (ticket_id TEXT PRIMARY KEY, run_id TEXT, output_json TEXT, status TEXT, updated_utc TEXT);
CREATE TABLE approvals (approval_id TEXT PRIMARY KEY, ticket_id TEXT, proposed_action_json TEXT, reasons TEXT,
                        status TEXT CHECK(status IN ('pending','approved','edited','rejected')), reviewer TEXT, decided_utc TEXT);
CREATE TABLE audit_log (event_id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, ticket_id TEXT, step TEXT,
                        result_json TEXT, confidence REAL, timestamp_utc TEXT);
""")
con.commit(); con.close()
for k,v in counts.items(): print(f"{k:18s} {v:4d} rows")
print("Created", db_path)
print("hello")