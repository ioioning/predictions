import os
import random
from datetime import datetime, time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Получаем переменные окружения (если деплоишь на Railway)
TOKEN = os.environ.get("TOKEN")
GROUP_CHAT_ID = int(os.environ.get("GROUP_CHAT_ID", "-100123456789"))  # по умолчанию фейковый ID

# Загружаем предсказания из файла
def load_predictions(filename="predictions.txt"):
    with open(filename, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

predictions = load_predictions()

# Храним, кто уже получал предсказание сегодня
user_predictions = {}

# Получить имя пользователя
def get_name(user):
    return user.first_name or user.username or f"id:{user.id}"

# Команда: личное предсказание
async def prediction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    name = get_name(user)
    today = datetime.now().date()

    if user_id in user_predictions and user_predictions[user_id]['date'] == today:
        await update.message.reply_text(f"{name}, ты уже получил предсказание на сегодня 🌒")
        return

    pred = random.choice(predictions)
    user_predictions[user_id] = {'date': today, 'prediction': pred}

    await update.message.reply_text(f"🔮 Предсказание для {name} на сегодня:\n{pred}")

# Команда: старт
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Напиши /предсказание, чтобы получить личное на сегодня.")

# Автоматическое сообщение в группу
async def daily_group_prediction(context: ContextTypes.DEFAULT_TYPE):
    pred = random.choice(predictions)
    await context.bot.send_message(chat_id=GROUP_CHAT_ID, text=f"🌅 Общее предсказание на день:\n{pred}")

# Планирование задачи
def schedule_daily_job(application):
    application.job_queue.run_daily(
        callback=daily_group_prediction,
        time=time(9, 0),  # 09:00 по серверному времени
        name="daily_group_prediction"
    )

# Основной запуск
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("предсказание", prediction))

    schedule_daily_job(app)

    print("Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()

