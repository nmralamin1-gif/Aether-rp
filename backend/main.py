from aiohttp import web
import sqlite3
import asyncio
from datetime import datetime
from database import init_db, DB_PATH
from ai_router import AIRouter
from prompt_builder import build_master_prompt
from memory_engine import process_turn_intelligence

async def serve_ui(request):
    return web.FileResponse("frontend/index.html")

async def chat_turn(request):
    data = await request.json()
    user_msg = data.get("message", "")

    director_note = await AIRouter.call_worker(
        "director_ai",
        "Kamu adalah Director AI. Tentukan dinamika emosional NPC, konsekuensi logis, atau kejutan kecil yang relevan secara singkat (maks 3 kalimat).",
        f"Aksi MC terbaru: {user_msg}"
    )

    master_sys = build_master_prompt(user_msg) + f"\n[ARAHAN SUTRADARA]: {director_note}"
    ai_reply = await AIRouter.call_worker("main_story", master_sys, user_msg)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute("INSERT INTO chat_history (role, sender_name, content, timestamp) VALUES (?, ?, ?, ?)", ("user", "MC", user_msg, now))
    c.execute("INSERT INTO chat_history (role, sender_name, content, timestamp) VALUES (?, ?, ?, ?)", ("assistant", "Narrator", ai_reply, now))
    conn.commit()
    conn.close()

    asyncio.create_task(process_turn_intelligence(user_msg, ai_reply))
    return web.json_response({"reply": ai_reply, "director_note": director_note})

async def add_provider(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO api_providers (name, base_url, api_key, models) VALUES (?, ?, ?, ?)",
              (d["name"], d["base_url"], d["api_key"], d["models"]))
    conn.commit()
    conn.close()
    return web.json_response({"status": "saved"})

async def set_worker(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO worker_config (worker_role, provider_id, model_name, temperature) VALUES (?, ?, ?, ?)",
              (d["worker_role"], d["provider_id"], d["model_name"], d.get("temperature", 0.7)))
    conn.commit()
    conn.close()
    return web.json_response({"status": "updated"})

async def get_full_state(request):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    res = {
        "providers": [dict(r) for r in c.execute("SELECT * FROM api_providers").fetchall()],
        "workers": [dict(r) for r in c.execute("SELECT * FROM worker_config").fetchall()],
        "characters": [dict(r) for r in c.execute("SELECT * FROM characters").fetchall()],
        "world": [dict(r) for r in c.execute("SELECT * FROM world_lore").fetchall()],
        "memories": [dict(r) for r in c.execute("SELECT * FROM memories ORDER BY id DESC").fetchall()],
        "settings": {r["key"]: r["value"] for r in c.execute("SELECT * FROM rp_settings").fetchall()},
        "history": [dict(r) for r in c.execute("SELECT * FROM chat_history").fetchall()]
    }
    conn.close()
    return web.json_response(res)

async def save_character(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO characters (name, age, appearance, personality, background, motivation, secrets, weaknesses, speech_style, habits, npc_relations, portrait_url, hidden_agenda)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
              (d.get("name"), d.get("age"), d.get("appearance"), d.get("personality"), d.get("background"),
               d.get("motivation"), d.get("secrets"), d.get("weaknesses"), d.get("speech_style"), d.get("habits"),
               d.get("npc_relations"), d.get("portrait_url"), d.get("hidden_agenda")))
    conn.commit()
    conn.close()
    return web.json_response({"status": "created"})

async def save_world(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO world_lore (category, title, content, is_canon_locked) VALUES (?, ?, ?, ?)",
              (d.get("category"), d.get("title"), d.get("content"), 1 if d.get("is_canon_locked") else 0))
    conn.commit()
    conn.close()
    return web.json_response({"status": "created"})

async def inject_memory(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO memories (layer, subject, content, importance, is_canon_locked, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
              (d.get("layer"), d.get("subject"), d.get("content"), d.get("importance", 8), 1 if d.get("is_canon_locked") else 0, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return web.json_response({"status": "injected"})

async def update_settings(request):
    d = await request.json()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for k, v in d.items():
        c.execute("INSERT OR REPLACE INTO rp_settings (key, value) VALUES (?, ?)", (k, str(v)))
    conn.commit()
    conn.close()
    return web.json_response({"status": "saved"})

if __name__ == "__main__":
    init_db()
    app = web.Application()
    app.router.add_get("/", serve_ui)
    app.router.add_get("/manifest.json", lambda r: web.FileResponse("frontend/manifest.json"))
    app.router.add_post("/api/chat", chat_turn)
    app.router.add_post("/api/providers", add_provider)
    app.router.add_post("/api/workers", set_worker)
    app.router.add_get("/api/state", get_full_state)
    app.router.add_post("/api/characters", save_character)
    app.router.add_post("/api/world", save_world)
    app.router.add_post("/api/memories", inject_memory)
    app.router.add_post("/api/settings", update_settings)
    web.run_app(app, host="127.0.0.1", port=8000)
