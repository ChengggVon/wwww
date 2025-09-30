import sqlite3

# 主動物資料庫（讀取詳細資料）
ANIMAL_DB_PATH = "db/animals.db"

def get_saved_db_path(email):
    # email 轉檔名安全字串
    safe_email = email.replace('@', '_at_').replace('.', '_dot_')
    return f"db/saved_{safe_email}.db"

def get_saved_animal_ids(email):
    db_path = get_saved_db_path(email)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS saved_animals (animal_id TEXT PRIMARY KEY)")
    cursor.execute("SELECT animal_id FROM saved_animals")
    ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return set(ids)

def save_animal(animal_id, email):
    db_path = get_saved_db_path(email)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS saved_animals (animal_id TEXT PRIMARY KEY)")
    cursor.execute("INSERT OR IGNORE INTO saved_animals (animal_id) VALUES (?)", (animal_id,))
    conn.commit()
    conn.close()

def get_animal_by_ids(ids, email, db_path=ANIMAL_DB_PATH):
    if not ids:
        return []
    placeholders = ','.join('?' for _ in ids)
    query = f"SELECT * FROM animals WHERE animal_id IN ({placeholders})"
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query, ids)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def delete_saved_animal(animal_id, email):
    db_path = get_saved_db_path(email)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS saved_animals (animal_id TEXT PRIMARY KEY)")
    cursor.execute("DELETE FROM saved_animals WHERE animal_id = ?", (animal_id,))
    conn.commit()
    conn.close()