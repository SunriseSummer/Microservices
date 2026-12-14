"""Independent durability lab. SQLite simulates a producer and a consumer in separate files."""
import sqlite3, tempfile
from pathlib import Path

def run(root):
    p = sqlite3.connect(root/'producer.db')
    p.executescript("""
    CREATE TABLE holds(show TEXT, seat TEXT, token TEXT UNIQUE, PRIMARY KEY(show,seat));
    CREATE TABLE outbox(id TEXT PRIMARY KEY, seat TEXT, sent INTEGER DEFAULT 0);
    """)
    def hold(token, crash=False):
        with p:
            p.execute("INSERT INTO holds VALUES ('night','A7',?)", (token,))
            if crash: raise RuntimeError("simulated fault")
            p.execute("INSERT INTO outbox(id,seat) VALUES(?,'A7')",(token,))
    try: hold("K7",True)
    except RuntimeError: pass
    assert p.execute("SELECT COUNT(*) FROM holds").fetchone()==(0,)
    assert p.execute("SELECT COUNT(*) FROM outbox").fetchone()==(0,)
    print("rollback               holds=0 outbox=0")
    hold("K7")
    try: hold("K8")
    except sqlite3.IntegrityError: pass
    else: raise AssertionError("seat sold twice")
    p.close()
    p = sqlite3.connect(root/'producer.db')
    assert p.execute("SELECT COUNT(*) FROM holds").fetchone()==(1,)
    assert p.execute("SELECT COUNT(*) FROM outbox").fetchone()==(1,)
    print("reopen                 holds=1 outbox=1")
    c = sqlite3.connect(root/'consumer.db')
    c.executescript("""
    CREATE TABLE inbox(id TEXT PRIMARY KEY);
    CREATE TABLE tally(n INTEGER);
    INSERT INTO tally VALUES(0);
    """)
    def relay(interrupted):
        event = p.execute("SELECT id FROM outbox WHERE sent=0").fetchone()
        assert event == ("K7",)
        with c:
            inserted = c.execute("INSERT INTO inbox VALUES (?) ON CONFLICT(id) DO NOTHING",event)
            if inserted.rowcount == 1:
                c.execute("UPDATE tally SET n=n+1")
        if not interrupted:
            with p: p.execute("UPDATE outbox SET sent=1 WHERE id=?",event)
    relay(True)
    relay(False)
    assert c.execute("SELECT n FROM tally").fetchone()==(1,)
    assert p.execute("SELECT sent FROM outbox").fetchone()==(1,)
    print("redelivery             deliveries=2 effects=1")
    print("PASS")
    p.close()
    c.close()
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d: run(Path(d))
