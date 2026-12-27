"""Additive releases after the legacy bootstrap. Never executescript inside a transaction."""
import sqlite3
from storage import now

def main53(db):
    db.execute("""CREATE TABLE identities(uid INTEGER PRIMARY KEY,scope TEXT UNIQUE,
        revision INTEGER DEFAULT 1,stamp INTEGER,otp TEXT DEFAULT '',alerts INTEGER DEFAULT 0,
        subject TEXT UNIQUE,google_email TEXT)""")
    db.execute("INSERT INTO identities(uid,scope,stamp) SELECT id,lower(hex(randomblob(16))),? FROM users",(now(),))
    db.execute("""CREATE TRIGGER scope57 AFTER INSERT ON users BEGIN
        INSERT INTO identities(uid,scope,stamp) VALUES(NEW.id,lower(hex(randomblob(16))),strftime('%s','now')); END""")
    for table,cols in [('people','display,grade,options'),('preferences','theme,avatar')]:
        for event in ('INSERT','UPDATE OF '+cols):
            db.execute(f"""CREATE TRIGGER revision_{table}_{event[:1]} AFTER {event} ON {table} BEGIN
                UPDATE identities SET revision=revision+1,stamp=strftime('%s','now') WHERE uid=NEW.uid; END""")

def main55(db):
    db.execute('CREATE TABLE trusted(id TEXT PRIMARY KEY,uid INTEGER,digest TEXT UNIQUE,name TEXT,expires INTEGER)')
    db.execute('CREATE TABLE events(id INTEGER PRIMARY KEY,uid INTEGER,stamp INTEGER,action TEXT,agent TEXT)')
    db.execute('CREATE INDEX events_user ON events(uid,id DESC)')
    db.execute('CREATE TABLE challenge(id TEXT PRIMARY KEY,uid INTEGER,kind TEXT,binding TEXT,body TEXT,expires INTEGER)')
    db.execute('CREATE INDEX expiry57 ON challenge(expires)')
    db.execute("CREATE TABLE presence(public TEXT PRIMARY KEY,seen INTEGER,label TEXT DEFAULT '',trust TEXT)")
    db.execute("""CREATE TRIGGER forget_device AFTER DELETE ON devices BEGIN
        DELETE FROM presence WHERE public=OLD.public; END""")
    db.execute("""CREATE TRIGGER clean_user AFTER DELETE ON users BEGIN
        DELETE FROM identities WHERE uid=OLD.id;
        DELETE FROM events WHERE uid=OLD.id;
        DELETE FROM challenge WHERE uid=OLD.id;
        DELETE FROM trusted WHERE uid=OLD.id; END""")
    db.execute("""CREATE TRIGGER clean_access AFTER UPDATE OF digest,locked,role ON users BEGIN
        DELETE FROM challenge WHERE uid=NEW.id;
        DELETE FROM trusted WHERE uid=NEW.id; END""")

def private53(db):
    db.execute('CREATE TABLE pupil.docs(id TEXT PRIMARY KEY,body TEXT,version INTEGER,stamp INTEGER)')
    db.execute('CREATE INDEX pupil.list_tools ON toolbox(tool,stamp DESC,id)')
    db.execute('CREATE INDEX pupil.recent_track ON track(stamp)')
    db.execute('CREATE TABLE pupil.receipts(id TEXT PRIMARY KEY,digest TEXT,result TEXT,stamp INTEGER)')
    db.execute('CREATE INDEX pupil.expire_receipts ON receipts(stamp)')

def private54(db):
    db.execute("""CREATE TABLE pupil.changes(seq INTEGER PRIMARY KEY AUTOINCREMENT,
             kind TEXT,ref TEXT,stamp INTEGER,gone INTEGER, UNIQUE(kind,ref))""")
    # The sequence is a server cursor, independent of browser dates and tool versions.
    for t,key,kind,gone in [('margin','@id',"'margin'",'@removed'),('folders','@id',"'folders'",'0'),
        ('track',"@grade||'/'||@num","'track'",'0'),('toolbox','@id','@tool','0'),('docs','@id',"'docs'",'0')]:
        db.execute(f"""INSERT INTO pupil.changes(kind,ref,stamp,gone)
              SELECT {kind},{key},?,{gone} FROM {t}""".replace('@',''),(now(),))
        for op in ('INSERT','UPDATE','DELETE'):
            deleted=op=='DELETE'
            event='UPDATE OF percent,position,done' if t=='track' and op=='UPDATE' else op
            db.execute(f"""CREATE TRIGGER pupil.mark_{t}_{op} AFTER {event} ON {t} BEGIN
                DELETE FROM changes WHERE kind={kind} AND ref=CAST({key} AS TEXT);
                INSERT INTO changes(kind,ref,stamp,gone) VALUES({kind},{key},strftime('%s','now'),{1 if deleted else gone});
                END""".replace('@','OLD.' if deleted else 'NEW.'))

STEPS={'main':[(53,main53),(55,main55)],'pupil':[(53,private53),(54,private54)]}
def version(db,name):
    if not db.execute(f"SELECT 1 FROM {name}.sqlite_master WHERE name='schema_log'").fetchone():return 52
    return db.execute(f"SELECT coalesce(max(version),52) FROM {name}.schema_log WHERE status='ok'").fetchone()[0]

def ensure(db,name):
    steps=STEPS[name]
    current=version(db,name)
    if current==steps[-1][0]:return
    if current>steps[-1][0]:raise sqlite3.DatabaseError('Schema mới hơn ứng dụng')
    owns=not db.in_transaction
    if owns:db.execute('BEGIN IMMEDIATE')
    db.execute(f'''CREATE TABLE IF NOT EXISTS {name}.schema_log(
        version INTEGER,stamp INTEGER,status TEXT,detail TEXT)''')
    db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS {name}.success ON schema_log(version) WHERE status='ok'")
    current=version(db,name)
    for v,apply in steps:
        if current>=v:continue
        sql=f'INSERT INTO {name}.schema_log VALUES(?,?,?,?)'
        db.execute('SAVEPOINT upgrade57')
        try:
            for check in ('quick_check','integrity_check'):
                if db.execute(f'PRAGMA {name}.{check}').fetchone()[0]!='ok':raise sqlite3.DatabaseError(check)
                if check=='quick_check':apply(db)
            db.execute(sql,(v,now(),'ok',apply.__name__))
            db.execute('RELEASE upgrade57')
        except Exception as exc:
            db.execute('ROLLBACK TO upgrade57')
            db.execute('RELEASE upgrade57')
            db.execute(sql,(v,now(),'failed',type(exc).__name__))
            # Called before domain writes, after session validation / legacy bootstrap.
            db.commit()
            raise
    if owns:db.commit()
