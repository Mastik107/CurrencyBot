import telebot
import requests
import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("token")
bot = telebot.TeleBot(token)


def get_rate(from_curr, to_curr):
    url = f"https://open.er-api.com/v6/latest/{from_curr}"
    response = requests.get(url)
    data = response.json()
    rate = data["rates"][to_curr]
    return rate


def get_all_rates(from_curr):
    url = f"https://open.er-api.com/v6/latest/{from_curr}"
    response = requests.get(url)
    data = response.json()
    all_rates = data["rates"]
    return all_rates


@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Чтобы посчитать валюту, введите сообщение по такому примеру: 100 usd rub. Или: 100 usd")


@bot.message_handler(commands=['usd'])
def send_usd_rate(message):
    rate = get_rate('USD', 'RUB')
    bot.reply_to(message, f"1 Доллар сейчас стоит {rate:.2f} руб.")


@bot.message_handler(commands=['eur'])
def send_eur_rate(message):
    rate = get_rate('EUR', 'RUB')
    bot.reply_to(message, f"Сейчас 1 евро стоит {rate:.2f} руб.")


@bot.message_handler(content_types=['text'])
def convert_currency(message):
    try:
        parts = message.text.split()
        amount = float(parts[0])
        if amount <= 0:
            bot.reply_to(message, "Сумма должна быть больше нуля")
            return
        from_curr = parts[1].upper()
        if len(parts) == 2:
            rates = get_all_rates(from_curr)
            popular = ["USD", "RUB", "EUR", "TRY", "KZT"]
            text = f"{amount} {from_curr} это:\n"
            for curr in popular:
                if curr == from_curr:
                    continue
                result = amount * rates[curr]
                text += f"• {result:.2f} {curr}\n"
            bot.reply_to(message, text)
        elif len(parts) == 3:
            to_curr = parts[2].upper()
            rate = get_rate(from_curr, to_curr)
            result = amount * rate
            bot.reply_to(message, f"Сейчас {amount} {from_curr} стоят {result:.2f} {to_curr}.")
        else:
            bot.reply_to(message, "Введите, например: 100 USD или 100 USD RUB")
    except (ValueError, IndexError, KeyError):
        bot.reply_to(message, "введите по такому формату: 100 USD RUB")

print("Бот успешно запущен...")
bot.infinity_polling()