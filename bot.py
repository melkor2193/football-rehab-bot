from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from config import TOKEN, REMINDER_TIMES, INJURIES
from handlers import start, button_handler
from utils import load_user, save_user, get_exercises_for_today
import datetime

async def send_morning_exercise(context):
    """Утренние упражнения"""
    job = context.job
    user_id = job.data
    
    user_data = load_user(user_id)
    if not user_data["reminders_enabled"] or not user_data["injury"]:
        return
    
    exercises = get_exercises_for_today(user_id)
    if not exercises:
        return
    
    text = "🌅 *Доброе утро! Время зарядки!*\n\nСегодняшние упражнения:\n"
    for i, ex in enumerate(exercises, 1):
        text += f"{i}. *{ex['name']}* — {ex['desc'][:50]}...\n"
    
    text += "\n👉 Открой меню и нажми '📋 Мой план упражнений' для подробностей!"
    
    await context.bot.send_message(
        chat_id=user_id,
        text=text,
        parse_mode="Markdown"
    )

async def send_ice_reminder(context):
    """Напоминание о льде"""
    job = context.job
    user_id = job.data
    
    user_data = load_user(user_id)
    if not user_data["reminders_enabled"] or not user_data["injury"]:
        return
    
    await context.bot.send_message(
        chat_id=user_id,
        text="❄️ *Напоминание:* Не забудь приложить лёд!\n\n"
             "15-20 минут, через ткань. Это уменьшит отёк и боль.",
        parse_mode="Markdown"
    )

async def send_pain_check(context):
    """Вечерняя оценка боли"""
    job = context.job
    user_id = job.data
    
    user_data = load_user(user_id)
    if not user_data["reminders_enabled"] or not user_data["injury"]:
        return
    
    await context.bot.send_message(
        chat_id=user_id,
        text="📊 *Время оценить боль*\n\n"
             "Как ты себя чувствуешь сегодня? Оцени боль по шкале 1-10.",
        parse_mode="Markdown"
    )

from datetime import time, timezone, timedelta

# Москва UTC+3
MOSCOW_TZ = timezone(timedelta(hours=3))

def schedule_reminders(application, user_id: int):
    """Настраивает напоминания для пользователя"""
    
    # Утренняя зарядка 9:00
    application.job_queue.run_daily(
        send_morning_exercise,
        time=time(hour=9, minute=0, tzinfo=MOSCOW_TZ),
        data=user_id,
        name=f"morning_{user_id}"
    )
    
    # Лёд 13:00
    application.job_queue.run_daily(
        send_ice_reminder,
        time=time(hour=13, minute=0, tzinfo=MOSCOW_TZ),
        data=user_id,
        name=f"ice1_{user_id}"
    )
    
    # Лёд 20:00
    application.job_queue.run_daily(
        send_ice_reminder,
        time=time(hour=20, minute=0, tzinfo=MOSCOW_TZ),
        data=user_id,
        name=f"ice2_{user_id}"
    )
    
    # Оценка боли 22:00
    application.job_queue.run_daily(
        send_pain_check,
        time=time(hour=22, minute=0, tzinfo=MOSCOW_TZ),
        data=user_id,
        name=f"pain_{user_id}"
    )

def main():
    application = Application.builder().token(TOKEN).build()
    reminders_available = application.job_queue is not None
    
    # Обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Загружаем существующих пользователей и восстанавливаем напоминания
    import os
    from pathlib import Path
    
    users_dir = Path("data/users")
    if users_dir.exists():
        for file in users_dir.glob("*.json"):
            user_id = int(file.stem)
            if reminders_available:
                schedule_reminders(application, user_id)
    
    print("🤖 Бот запущен!")
    if not reminders_available:
        print(
            "⚠️ Напоминания отключены: установите python-telegram-bot[job-queue], "
            "чтобы включить JobQueue."
        )
    application.run_polling()

if __name__ == "__main__":
    main()