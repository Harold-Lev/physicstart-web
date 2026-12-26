"""Additive and transactional migrations. Keep the v4 bootstrapping markers."""
from storage import get,put

SYSTEM="""
CREATE TABLE people(uid INTEGER PRIMARY KEY,display TEXT DEFAULT '',grade INTEGER DEFAULT 10,joined INTEGER,email TEXT UNIQUE COLLATE NOCASE,options TEXT DEFAULT '{}',tour INTEGER DEFAULT 0,last_tick INTEGER DEFAULT 0);
INSERT INTO people(uid) SELECT id FROM users;
CREATE TABLE devices(session TEXT PRIMARY KEY,public TEXT UNIQUE,stamp INTEGER,agent TEXT);
CREATE TABLE codes(uid INTEGER,purpose TEXT,email TEXT COLLATE NOCASE,binding TEXT,digest TEXT,sent INTEGER,expires INTEGER,tries INTEGER,PRIMARY KEY(uid,purpose));
CREATE INDEX code_exp ON codes(expires);
CREATE TABLE mail_log(id INTEGER PRIMARY KEY,stamp INTEGER,kind TEXT,result TEXT);
CREATE TABLE study(uid INTEGER,day TEXT,seconds INTEGER DEFAULT 0,finished INTEGER DEFAULT 0,PRIMARY KEY(uid,day));
CREATE TABLE counts(day TEXT,kind TEXT,label TEXT,n INTEGER,PRIMARY KEY(day,kind,label));
CREATE TABLE tickets(code TEXT PRIMARY KEY,uid INTEGER,kind TEXT,title TEXT,body TEXT,url TEXT,lesson TEXT,state INTEGER DEFAULT 0,answer TEXT DEFAULT '',memo TEXT DEFAULT '',created INTEGER,stamp INTEGER);
CREATE INDEX ticket_owner ON tickets(uid,created);
CREATE TABLE drafts(uid INTEGER,item TEXT,stamp INTEGER,body BLOB,PRIMARY KEY(uid,item));
CREATE TABLE revisions(id INTEGER PRIMARY KEY,item TEXT,stamp INTEGER,body BLOB);
CREATE INDEX edit_history ON revisions(item,id);
CREATE TABLE faq(id INTEGER PRIMARY KEY,question TEXT,answer TEXT)
"""
PRIVATE="""
CREATE TABLE pupil.track(grade INTEGER,num INTEGER,stamp INTEGER,position TEXT,percent INTEGER DEFAULT 0,done INTEGER,PRIMARY KEY(grade,num));
CREATE TABLE pupil.visits(url TEXT PRIMARY KEY,title TEXT,stamp INTEGER);
CREATE TABLE pupil.queries(term TEXT PRIMARY KEY,stamp INTEGER);
CREATE TABLE pupil.folders(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT UNIQUE);
ALTER TABLE pupil.margin ADD COLUMN created INTEGER;
ALTER TABLE pupil.margin ADD COLUMN removed INTEGER DEFAULT 0;
ALTER TABLE pupil.margin ADD COLUMN pinned INTEGER DEFAULT 0;
ALTER TABLE pupil.margin ADD COLUMN folder INTEGER DEFAULT 0;
ALTER TABLE pupil.margin ADD COLUMN kind TEXT DEFAULT 'note';
ALTER TABLE pupil.margin ADD COLUMN source TEXT;
CREATE UNIQUE INDEX pupil.saved ON margin(source) WHERE source IS NOT NULL;
CREATE TABLE pupil.threads(id INTEGER PRIMARY KEY,title TEXT,context TEXT,stamp INTEGER);
ALTER TABLE pupil.chat ADD COLUMN mid TEXT;
ALTER TABLE pupil.chat ADD COLUMN star INTEGER DEFAULT 0;
ALTER TABLE pupil.chat ADD COLUMN vote INTEGER DEFAULT 0;
ALTER TABLE pupil.chat ADD COLUMN stamp INTEGER;
UPDATE pupil.chat SET mid=lower(hex(randomblob(12)));
CREATE UNIQUE INDEX pupil.message_id ON chat(mid);
CREATE INDEX pupil.message_thread ON chat(thread);
INSERT INTO pupil.threads SELECT thread,substr(q,1,54),'{}',NULL FROM chat GROUP BY thread HAVING min(rowid);
UPDATE pupil.threads SET context=(SELECT context FROM conversation) WHERE id=(SELECT thread FROM conversation);
CREATE TABLE pupil.upgrade5(ok INTEGER)
"""

def script(db,sql):
    for part in sql.split(';'):
        if part.strip():
            db.execute(part)

def system(db):
    if get(db,'release5'):return
    with db:
        db.execute('BEGIN IMMEDIATE')
        if get(db,'release5'):return
        script(db,SYSTEM)
        db.execute("""CREATE TRIGGER remove_device AFTER DELETE ON sessions
         BEGIN DELETE FROM devices WHERE session=OLD.hash; END""")
        db.execute("""CREATE TRIGGER init_profile AFTER INSERT ON users
         BEGIN INSERT INTO people(uid,joined) VALUES(NEW.id, CAST(strftime('%s','now') AS INTEGER)); END""")
        db.execute("""CREATE TRIGGER email_security AFTER UPDATE OF digest,locked,role ON users
         BEGIN DELETE FROM codes WHERE uid=NEW.id; END""")
        db.execute("INSERT INTO devices SELECT hash,lower(hex(randomblob(16))),NULL,'Phiên trước v5.0' FROM sessions")
        put(db,'release5',1)

def pupil(db):
    if db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='upgrade5'").fetchone():return
    import notebook
    if not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    if db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='upgrade5'").fetchone():return
    notebook.ensure(db)
    script(db,PRIVATE)

def performance(db):
    if get(db,'release51'):return
    with db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE INDEX IF NOT EXISTS daily_owner ON daily(uid,day)')
        db.execute('CREATE INDEX IF NOT EXISTS code_user ON codes(uid,expires)')
        put(db,'release51',1)

def private_index(db):
    if db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='margin_sort'").fetchone():return
    if not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    db.execute('CREATE INDEX IF NOT EXISTS pupil.margin_sort ON margin(removed,pinned DESC,stamp DESC)')
    db.execute('CREATE INDEX IF NOT EXISTS pupil.visit_stamp ON visits(stamp)')

def tools(db):
    if db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='toolbox'").fetchone():return
    if not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    db.execute("""CREATE TABLE IF NOT EXISTS pupil.toolbox(id TEXT PRIMARY KEY,tool TEXT,kind TEXT,title TEXT,
               body TEXT,bytes INTEGER,stamp INTEGER,version INTEGER,due INTEGER)""")
    db.execute('CREATE INDEX IF NOT EXISTS pupil.due_cards ON toolbox(due) WHERE due IS NOT NULL')
