import sqlite3

DB_NAME = "movies.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            code TEXT PRIMARY KEY,
            file_id TEXT NOT NULL,
            name TEXT,
            lang TEXT,
            quality TEXT,
            message_id INTEGER,
            channel_id INTEGER
        )
    ''')
    cursor.execute('DROP TABLE IF EXISTS channels')
    cursor.execute('''
        CREATE TABLE channels (
            chat_id TEXT PRIMARY KEY,
            name TEXT,
            url TEXT,
            style TEXT,
            emoji_id TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS join_requests (
            user_id INTEGER,
            chat_id TEXT,
            PRIMARY KEY (user_id, chat_id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS saved_movies (
            user_id INTEGER,
            code TEXT,
            PRIMARY KEY (user_id, code)
        )
    ''')
    conn.commit()
    conn.close()

def add_channel(chat_id, name, url, style, emoji_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO channels (chat_id, name, url, style, emoji_id) VALUES (?, ?, ?, ?, ?)', (str(chat_id), name, url, style, emoji_id))
    conn.commit()
    conn.close()

def remove_channel(chat_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM channels WHERE chat_id = ?', (str(chat_id),))
    conn.commit()
    conn.close()

def get_channels():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Check if old table still exists, handled by DROP TABLE during init_db, but init_db must be called
    try:
        cursor.execute('SELECT chat_id, name, url, style, emoji_id FROM channels')
    except sqlite3.OperationalError:
        cursor.execute('SELECT chat_id, name, url, "primary", "" FROM channels')
    result = cursor.fetchall()
    conn.close()
    return [{"chat_id": row[0], "name": row[1], "url": row[2], "style": row[3], "emoji_id": row[4]} for row in result]

def add_join_request(user_id, chat_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO join_requests (user_id, chat_id) VALUES (?, ?)', (user_id, str(chat_id)))
    conn.commit()
    conn.close()

def has_join_request(user_id, chat_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM join_requests WHERE user_id = ? AND chat_id = ?', (user_id, str(chat_id)))
    result = cursor.fetchone()
    conn.close()
    return bool(result)

def add_movie(code, file_id, name, lang, quality, message_id=None, channel_id=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO movies (code, file_id, name, lang, quality, message_id, channel_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (code, file_id, name, lang, quality, message_id, channel_id))
    conn.commit()
    conn.close()

def get_movie(code):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT file_id, name, lang, quality FROM movies WHERE code = ?', (code,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            "file_id": result[0],
            "name": result[1],
            "lang": result[2],
            "quality": result[3]
        }
    return None

def save_movie(user_id, code):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO saved_movies (user_id, code) VALUES (?, ?)', (user_id, code))
    conn.commit()
    conn.close()

def remove_saved_movie(user_id, code):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM saved_movies WHERE user_id = ? AND code = ?', (user_id, code))
    conn.commit()
    conn.close()

def get_saved_movies(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT m.code, m.name, m.lang, m.quality, m.file_id
        FROM saved_movies s
        JOIN movies m ON s.code = m.code
        WHERE s.user_id = ?
    ''', (user_id,))
    result = cursor.fetchall()
    conn.close()
    return [{"code": r[0], "name": r[1], "lang": r[2], "quality": r[3], "file_id": r[4]} for r in result]
