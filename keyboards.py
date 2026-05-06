from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import INJURIES

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🩺 Выбрать травму", callback_data="select_injury")],
        [InlineKeyboardButton("📋 Мой план упражнений", callback_data="today_exercises")],
        [InlineKeyboardButton("📊 Оценить боль", callback_data="log_pain")],
        [InlineKeyboardButton("📈 Мой прогресс", callback_data="my_progress")],
        [InlineKeyboardButton("🚨 Красные флаги", callback_data="red_flags")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")]
    ])

def injury_menu():
    buttons = []
    for key, injury in INJURIES.items():
        buttons.append([InlineKeyboardButton(injury["name"], callback_data=f"injury_{key}")])
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

def stage_menu(injury_key):
    from config import INJURIES
    injury = INJURIES[injury_key]
    buttons = []
    for stage in injury["stages"]:
        buttons.append([InlineKeyboardButton(stage["name"], callback_data=f"stage_{injury_key}_{stage['id']}")])
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="select_injury")])
    return InlineKeyboardMarkup(buttons)

def pain_scale():
    buttons = []
    row = []
    for i in range(1, 11):
        emoji = "🟢" if i <= 3 else "🟡" if i <= 6 else "🔴"
        row.append(InlineKeyboardButton(f"{emoji} {i}", callback_data=f"pain_{i}"))
        if len(row) == 5:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

def red_flags_menu():
    buttons = []
    for key, injury in INJURIES.items():
        buttons.append([InlineKeyboardButton(injury["name"], callback_data=f"redflag_{key}")])
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

def exercise_menu(has_gif=False):
    buttons = [
        [InlineKeyboardButton("✅ Сделано!", callback_data="exercise_done")],
        [InlineKeyboardButton("➡️ Следующее упражнение", callback_data="next_exercise")]
    ]
    if has_gif:
        buttons.insert(0, [InlineKeyboardButton("🎥 Показать гифку", callback_data="show_gif")])
    buttons.append([InlineKeyboardButton("🔙 В меню", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

def back_button(callback="main_menu"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data=callback)]])