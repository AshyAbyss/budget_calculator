import sqlite3, json, sys
try:
    conn = sqlite3.connect('calculator/db.sqlite3')
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='calcu_income'")
    if not cur.fetchone():
        print('NO_TABLE')
        sys.exit(0)
    cur.execute('PRAGMA table_info(calcu_income)')
    cols = [r[1] for r in cur.fetchall()]
    cur.execute('SELECT * FROM calcu_income')
    rows = cur.fetchall()
    print(json.dumps({'cols': cols, 'rows': rows}))
except Exception as e:
    print('ERROR', repr(e))
finally:
    try: conn.close()
    except: pass
