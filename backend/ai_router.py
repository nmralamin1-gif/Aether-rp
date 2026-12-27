import aiohttp
import sqlite3
from database import DB_PATH

class AIRouter:
    @staticmethod
    async def call_worker(worker_role: str, system_prompt: str, user_prompt: str) -> str:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        worker = c.execute("SELECT * FROM worker_config WHERE worker_role = ?", (worker_role,)).fetchone()
        if not worker:
            worker = c.execute("SELECT * FROM worker_config WHERE worker_role = 'main_story'").fetchone()
        
        if not worker:
            conn.close()
            return "[Error: Konfigurasi API Provider belum diatur di tab AI & API]"

        provider = c.execute("SELECT * FROM api_providers WHERE id = ?", (worker["provider_id"],)).fetchone()
        conn.close()

        headers = {
            "Authorization": f"Bearer {provider['api_key']}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "AetherRP Termux Engine"
        }

        payload = {
            "model": worker["model_name"],
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": worker["temperature"]
        }

        timeout = aiohttp.ClientTimeout(total=90)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            try:
                url = f"{provider['base_url'].rstrip('/')}/chat/completions"
                async with session.post(url, headers=headers, json=payload) as res:
                    res.raise_for_status()
                    data = await res.json()
                    return data["choices"][0]["message"]["content"]
            except Exception as e:
                return f"[Worker {worker_role} Error: {str(e)}]"
