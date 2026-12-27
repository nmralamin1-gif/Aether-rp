import json
import sqlite3
from datetime import datetime
from database import DB_PATH
from ai_router import AIRouter

async def process_turn_intelligence(user_msg: str, ai_reply: str):
    extract_prompt = """
    Analisis percakapan roleplay berikut dan ekstrak fakta baru ke dalam format JSON array:
    [{"layer": "event|relationship|character|ledger|timeline", "subject": "nama karakter/topik", "content": "ringkasan fakta padat", "importance": 1-10}]
    Hanya keluarkan JSON valid tanpa markdown.
    """
    raw_memories = await AIRouter.call_worker("memory_ai", extract_prompt, f"MC: {user_msg}\nStory: {ai_reply}")
    
    try:
        parsed = json.loads(raw_memories.strip("`json\n "))
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        for item in parsed:
            c.execute(
                "INSERT INTO memories (layer, subject, content, importance, timestamp) VALUES (?, ?, ?, ?, ?)",
                (item.get("layer", "event"), item.get("subject", "Umum"), item.get("content", ""), item.get("importance", 5), datetime.now().isoformat())
            )
        conn.commit()
        conn.close()
    except Exception:
        pass
