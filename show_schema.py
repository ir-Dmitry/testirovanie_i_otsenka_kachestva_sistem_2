import sqlite3
import os

DB_FILE = "monster_game.db"

if not os.path.exists(DB_FILE):
    print(f"❌ Ошибка: Файл {DB_FILE} не найден!")
    exit(1)

conn = sqlite3.connect(DB_FILE)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = [row[0] for row in cursor.fetchall()]

for table in tables:
    print(f"    {table} {{")
    cursor.execute(f"PRAGMA table_info({table})")
    cols = cursor.fetchall()
    for col in cols:
        name = col[1]
        dtype = col[2]
        pk = "PK" if col[5] else ""
        print(f"        {dtype} {name} {pk}")
    
    print("    }")

for table in tables:
    cursor.execute(f"PRAGMA foreign_key_list({table})")
    fks = cursor.fetchall()
    for fk in fks:
        target_table = fk[2]
        from_col = fk[3]
        print(f"    {table} ||--o| {target_table} : {from_col}")

conn.close()