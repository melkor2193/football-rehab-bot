from telegram import Update
from telegram.ext import ContextTypes
from keyboards import *
from utils import *
from config import INJURIES, RED_FLAGS
from datetime import datetime

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = load_user(user_id)
    save_user(user_id, data)
    
    await update.message.reply_text(
        "⚽ *Бот помощник в реабилитации*\n\n"
        "Привет! Я помогу тебе восстановиться после травмы и вернуться на поле.\n\n"
        "⚠️ *Важно:* я не заменяю врача, но дам чёткий план действий.\n"
        "При серьёзных симптомах — сразу к травматологу!",
        reply_markup=main_menu(),
        parse_mode="Markdown"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = update.effective_user.id
    user_data = load_user(user_id)
    
    if data == "main_menu":
        await query.edit_message_text(
            "⚽ *Главное меню*\n\nЧем могу помочь?",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
    
    elif data == "select_injury":
        await query.edit_message_text(
            "🩺 *Выбери, что болит:*",
            reply_markup=injury_menu(),
            parse_mode="Markdown"
        )
    
    elif data.startswith("injury_"):
        injury_key = data.replace("injury_", "")
        injury = INJURIES[injury_key]
        await query.edit_message_text(
            f"🩺 *{injury['name']}*\n\nВыбери этап восстановления:",
            reply_markup=stage_menu(injury_key),
            parse_mode="Markdown"
        )
    
    elif data.startswith("stage_"):
        _, injury_key, stage_id = data.split("_")
        user_data["injury"] = injury_key
        user_data["stage"] = stage_id
        user_data["exercise_day"] = 0
        save_user(user_id, user_data)
        
        injury = INJURIES[injury_key]
        stage = next(s for s in injury["stages"] if s["id"] == stage_id)
        
        await query.edit_message_text(
            f"✅ *Этап выбран!*\n\n"
            f"🩺 {injury['name']}\n"
            f"📍 {stage['name']}\n\n"
            f"_{stage['desc']}_\n\n"
            f"Теперь я буду присылать тебе упражнения и напоминания.",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
    
    elif data == "today_exercises":
        exercises = get_exercises_for_today(user_id)
        if not exercises:
            await query.edit_message_text(
                "❌ Сначала выбери травму и этап в разделе '🩺 Выбрать травму'",
                reply_markup=back_button()
            )
            return
        
        context.user_data["exercises"] = exercises
        context.user_data["current_exercise"] = 0
        
        await show_exercise(query, context)
    
    elif data == "next_exercise":
        context.user_data["current_exercise"] += 1
        await show_exercise(query, context)
    
    elif data == "exercise_done":
        current = context.user_data.get("current_exercise", 0)
        total = len(context.user_data.get("exercises", []))
        
        if current + 1 >= total:
            user_data["exercise_day"] += 1
            save_user(user_id, user_data)
            await query.edit_message_text(
                "🎉 *Отлично! Все упражнения выполнены!*\n\n"
                "Завтра я пришлю новый комплекс. Восстановление идёт!",
                reply_markup=main_menu(),
                parse_mode="Markdown"
            )
        else:
            context.user_data["current_exercise"] += 1
            await show_exercise(query, context)
    
    elif data == "show_gif":
        exercises = context.user_data.get("exercises", [])
        current = context.user_data.get("current_exercise", 0)
        if current < len(exercises):
            ex = exercises[current]
            if ex.get("gif"):
                await query.message.reply_animation(
                    ex["gif"],
                    caption=f"🎥 {ex['name']}"
                )
            else:
                await query.answer("Гифка пока не добавлена 😔")
    
    elif data == "log_pain":
        await query.edit_message_text(
            "📊 *Оцени уровень боли сейчас*\n\n"
            "1 — нет боли, 10 — невыносимая боль",
            reply_markup=pain_scale(),
            parse_mode="Markdown"
        )
    
    elif data.startswith("pain_"):
        level = int(data.split("_")[1])
        add_pain_entry(user_id, level)
        
        # Анализ тренда
        history = load_user(user_id)["pain_log"]
        trend = ""
        if len(history) >= 2:
            prev = history[-2]["level"]
            if level < prev:
                trend = "\n\n📉 *Тенденция:* Боль уменьшается! Отлично! 💪"
            elif level > prev:
                trend = "\n\n📈 *Тенденция:* Боль усилилась. Возможно, стоит снизить нагрузку."
        
        await query.edit_message_text(
            f"✅ Записано: {'🔴' * level}{'⚪' * (10-level)} ({level}/10){trend}",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
    
    elif data == "my_progress":
        history = get_pain_history(user_id)
        injury_key = user_data.get("injury")
        stage_id = user_data.get("stage")
        
        info = ""
        if injury_key and stage_id:
            injury = INJURIES[injury_key]
            stage = next(s for s in injury["stages"] if s["id"] == stage_id)
            info = f"🩺 *Текущая травма:* {injury['name']}\n📍 *Этап:* {stage['name']}\n\n"
        
        await query.edit_message_text(
            f"{info}{history}\n\n"
            f"📅 *Дней в программе:* {(datetime.now() - datetime.fromisoformat(user_data['joined_at'])).days}",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
    
    elif data == "red_flags":
        await query.edit_message_text(
            "🚨 *Красные флаги*\n\n"
            "Выбери травму, чтобы увидеть опасные симптомы.\n"
            "⚠️ При их появлении — *немедленно к врачу!*",
            reply_markup=red_flags_menu(),
            parse_mode="Markdown"
        )
    
    elif data.startswith("redflag_"):
        injury_key = data.replace("redflag_", "")
        flags = RED_FLAGS.get(injury_key, [])
        injury_name = INJURIES[injury_key]["name"]
        
        text = f"🚨 *{injury_name} — Красные флаги:*\n\n" + "\n".join(flags)
        text += "\n\n⚠️ *При появлении этих симптомов — срочно обратитесь к травматологу!*"
        
        await query.edit_message_text(
            text,
            reply_markup=back_button("red_flags"),
            parse_mode="Markdown"
        )
    
    elif data == "settings":
        await query.edit_message_text(
            "⚙️ *Настройки*\n\n"
            f"Напоминания: {'✅ Включены' if user_data['reminders_enabled'] else '❌ Выключены'}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔔 Вкл/Выкл напоминания", callback_data="toggle_reminders")],
                [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
            ]),
            parse_mode="Markdown"
        )
    
    elif data == "toggle_reminders":
        user_data["reminders_enabled"] = not user_data["reminders_enabled"]
        save_user(user_id, user_data)
        await query.answer(f"Напоминания {'включены' if user_data['reminders_enabled'] else 'выключены'}")

async def show_exercise(query, context):
    exercises = context.user_data.get("exercises", [])
    current = context.user_data.get("current_exercise", 0)
    
    if current >= len(exercises):
        await query.edit_message_text(
            "🎉 *Все упражнения выполнены!*",
            reply_markup=main_menu(),
            parse_mode="Markdown"
        )
        return
    
    ex = exercises[current]
    text = (
        f"📋 *Упражнение {current + 1} из {len(exercises)}*\n\n"
        f"*{ex['name']}*\n\n"
        f"📝 *Описание:*\n{ex['desc']}\n\n"
        f"📊 *Подходы:* {ex['sets']}\n"
        f"⏱ *Отдых:* {ex['rest']}\n\n"
        f"💡 *Советы:*\n_{ex['tips']}_"
    )
    
    has_gif = ex.get("gif") is not None
    await query.edit_message_text(
        text,
        reply_markup=exercise_menu(has_gif),
        parse_mode="Markdown"
    )
    
    ex = exercises[current]
    text = (
        f"📋 *Упражнение {current + 1} из {len(exercises)}*\n\n"
        f"*{ex['name']}*\n\n{ex['desc']}"
    )
    
    has_gif = ex.get("gif") is not None
    await query.edit_message_text(
        text,
        reply_markup=exercise_menu(has_gif),
        parse_mode="Markdown"
    )