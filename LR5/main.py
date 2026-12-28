import telebot
from telebot import types

TOKEN = '-'
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    btn1 = types.KeyboardButton('Кнопка №1')
    btn2 = types.KeyboardButton('О боте')

    markup.add(btn1, btn2)

    bot.send_message(
        message.chat.id,
        f"Добро пожаловать, {message.from_user.first_name}! Выберите действие:",
        reply_markup=markup
    )

@bot.message_handler(content_types=['text'])
def handle_text(message):
    if message.text == 'Кнопка №1':
        bot.send_message(message.chat.id, "Кнопка №1")

    elif message.text == 'О боте':
        bot.send_message(message.chat.id, "Бот для ЛР№5")

    else:
        bot.send_message(message.chat.id, "Неизвестная команда")

if __name__ == '__main__':
    bot.infinity_polling()
