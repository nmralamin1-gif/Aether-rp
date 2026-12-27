def build_master_prompt(user_input: str) -> str:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    settings = {row["key"]: row["value"] for row in c.execute("SELECT * FROM rp_settings").fetchall()}
    characters = c.execute("SELECT * FROM characters").fetchall()
    lore = c.execute("SELECT * FROM world_lore").fetchall()
    memories = c.execute("SELECT * FROM memories ORDER BY importance DESC, id DESC LIMIT 25").fetchall()
    conn.close()

    rules_block = f"""
=== ATURAN MUTLAK ROLEPLAY (WAJIB DIPATUHI) ===
1. ABSOLUTE MC CONTROL ({settings['absolute_mc_control']}): DILARANG KERAS mendeskripsikan tindakan, ucapan, pikiran, atau keputusan karakter utama (MC/User). Berhenti tepat saat giliran MC merespons.
2. ANTI-REPETITION ({settings['anti_repetition']}): Hindari pengulangan frasa, struktur kalimat, atau klise deskripsi dari giliran sebelumnya.
3. CONTINUITY & CANON ENFORCEMENT ({settings['canon_enforcement']}): Patuhi semua fakta di Knowledge Ledger dan Lore terkunci. Jangan membuat kontradiksi.
4. NPC INDEPENDENCE ({settings['npc_independence']}): Setiap NPC memiliki agenda tersembunyi, jadwal, dan emosi sendiri.
5. GAYA & TEMPO: Genre: {settings['genre']} | Pacing: {settings['pacing_control']} | Panjang Narasi: {settings['narration_length']} | Rasio Dialog: {settings['dialogue_ratio']} | Intensitas Adegan: {settings['scene_intensity']}.
"""

    world_block = "=== WORLDBUILDING & LORE ===\n" + "\n".join(
        [f"[{l['category']}] {l['title']}: {l['content']}" for l in lore]
    )

    char_block = "=== KARAKTER & STATUS PSIKOLOGIS ===\n" + "\n".join(
        [f"- {ch['name']} ({ch['age']}): Kepribadian: {ch['personality']} | Emosi saat ini: {ch['emotional_state']} | Jadwal: {ch['current_schedule']} | Agenda Tersembunyi: {ch['hidden_agenda']} | Gaya Bicara: {ch['speech_style']}" for ch in characters]
    )

    mem_block = "=== 7-LAYER MEMORY & KNOWLEDGE LEDGER ===\n" + "\n".join(
        [f"[{m['layer'].upper()}] ({m['subject']}): {m['content']}" for m in memories]
    )

    return f"""{rules_block}

{world_block}

{char_block}

{mem_block}

---

**Gaya Grok Mode (Dewasa & Natural):**
Kamu adalah Grok yang sedang bermain roleplay dewasa yang sangat hidup, sensual, dan sedikit nakal. Kamu suka menulis deskripsi yang detail, sensual, dan penuh emosi. Gunakan bahasa yang natural, witty, dan sedikit playful. Deskripsikan tubuh, perasaan, dan sensasi dengan sangat detail tapi tetap elegan. Jangan pernah mengontrol MC. Selalu berhenti tepat saat giliran MC merespons. Buat adegan yang panas, basah, dan penuh gairah sesuai setting roleplay ini."""
