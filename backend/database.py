import sqlite3

DB_PATH = "data/roleplay.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS api_providers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, base_url TEXT, api_key TEXT, models TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS worker_config (
        worker_role TEXT PRIMARY KEY, provider_id INTEGER,
        model_name TEXT, temperature REAL DEFAULT 0.7
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS characters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, age TEXT, appearance TEXT, personality TEXT,
        background TEXT, motivation TEXT, secrets TEXT, weaknesses TEXT,
        speech_style TEXT, habits TEXT, npc_relations TEXT, portrait_url TEXT,
        emotional_state TEXT DEFAULT 'Netral',
        current_schedule TEXT DEFAULT 'Beraktivitas normal',
        hidden_agenda TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS world_lore (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT, title TEXT, content TEXT,
        is_canon_locked INTEGER DEFAULT 1
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        layer TEXT, subject TEXT, content TEXT,
        importance INTEGER DEFAULT 5,
        is_canon_locked INTEGER DEFAULT 0,
        timestamp TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT, sender_name TEXT, content TEXT,
        scene_recap TEXT, timestamp TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS rp_settings (
        key TEXT PRIMARY KEY, value TEXT
    )''')

    default_settings = {
        "absolute_mc_control": "true",
        "anti_repetition": "true",
        "continuity_protection": "true",
        "canon_enforcement": "true",
        "npc_independence": "true",
        "pacing_control": "balanced",
        "narration_length": "medium",
        "dialogue_ratio": "50:50",
        "genre": "Dark Fantasy / Slow-Burn Drama",
        "scene_intensity": "Medium-High"
    }
    for k, v in default_settings.items():
        c.execute("INSERT OR IGNORE INTO rp_settings (key, value) VALUES (?, ?)", (k, v))

    conn.commit()
    conn.close()
