import os
import threading
from flask import Flask
import telebot
import google.generativeai as genai

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_KEY")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")
bot = telebot.TeleBot(TELEGRAM_TOKEN)

app = Flask(__name__)

@app.route("/")
def index():
    return "Bot is running"

@app.route("/health")
def health():
    return "OK"

PROMPT = """Ты — дружелюбный ассистент. Отвечай на любые вопросы.
ЗАПРЕЩЕНО: 18+, секс, эротика, насилие, наркотики, оружие, суицид, взлом.
Если вопрос нарушает правила — вежливо откажись и предложи другую тему.
Отвечай кратко, по-русски."""

@bot.message_handler(func=lambda m: True)
def handle(message):
    try:
        response = model.generate_content(PROMPT + "\n\nПользователь: " + (message.text or ""))
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, "Ошибка: " + str(e))

def run_bot():
    bot.polling(none_stop=True)

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
