import os, sqlite3
db = r"C:\webAI\open-webui\backend\data\ingest.db"
os.makedirs(os.path.dirname(db), exist_ok=True)
con = sqlite3.connect(db)
cur = con.cursor()
cur.execute('''
CREATE TABLE IF NOT EXISTS ingest_queue (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kb_id TEXT NOT NULL,
  file_path TEXT,
  file_url TEXT,
  status TEXT NOT NULL DEFAULT 'PENDING',
  error_message TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)
''')
cur.execute("CREATE INDEX IF NOT EXISTS idx_ingest_queue_status ON ingest_queue(status)")
con.commit()
con.close()
print("OK:", db)
