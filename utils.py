import json
import os
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("data/users")
DATA_DIR.mkdir(parents=True, exist_ok=True)

def get_user_file(user_id: int) -> Path:
    return DATA_DIR / f"{user_id}.json"

def load_user(user_id: int) -> dict:
    file_path = get_user_file(user_id)
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "user_id": user_id,
        "injury": None,
        "stage": None,
        "pain_log": [],
        "exercise_day": 0,
        "reminders_enabled": True,
        "joined_at": datetime.now().isoformat()
    }

def save_user(user_id: int, data: dict):
    with open(get_user_file(user_id), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_pain_entry(user_id: int, level: int, note: str = ""):
    data = load_user(user_id)
    entry = {
        "date": datetime.now().isoformat(),
        "level": level,
        "note": note
    }
    data["pain_log"].append(entry)
    save_user(user_id, data)

def get_pain_history(user_id: int) -> str:
    data = load_user(user_id)
    if not data["pain_log"]:
        return "Пока нет записей."
    
    lines = ["📊 *История боли:*\n"]
    for entry in data["pain_log"][-7:]:  # Последние 7 записей
        date = entry["date"][:10]
        level = entry["level"]
        bar = "🔴" * level + "⚪" * (10 - level)
        lines.append(f"{date}: {bar} ({level}/10)")
    
    return "\n".join(lines)

def get_exercises_for_today(user_id: int) -> list:
    """Возвращает 3-5 упражнений для текущего этапа"""
    from config import INJURIES, EXERCISES
    import random
    
    data = load_user(user_id)
    injury_key = data.get("injury")
    stage_id = data.get("stage")
    
    if not injury_key or not stage_id:
        return []
    
    injury = INJURIES[injury_key]
    stage = next((s for s in injury["stages"] if s["id"] == stage_id), None)
    
    if not stage:
        return []
    
    exercise_keys = stage["exercises"]
    # Берём 3-5 случайных, но детерминированных по дню
    random.seed(data.get("exercise_day", 0))
    selected = random.sample(exercise_keys, min(4, len(exercise_keys)))
    random.seed()  # Сброс
    
    return [EXERCISES[k] for k in selected]