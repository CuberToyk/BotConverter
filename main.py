import telebot
from telebot import types
from config import TOKEN
from extensions import CryptoConverter, APIException

bot = telebot.TeleBot(TOKEN)

# Доступные валюты
AVAILABLE_CURRENCIES = {
    'USD': 'Доллар США',
    'EUR': 'Евро',
    'RUB': 'Российский рубль',
    'BTC': 'Биткоин',
    'ETH': 'Эфириум'
}


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    instructions = (
        "Привет! Я бот для конвертации валют.\n\n"
        "Чтобы конвертировать валюту, отправьте сообщение в формате:\n"
        "<валюта1> <валюта2> <количество>\n\n"
        "Например:\n"
        "доллар рубль 100\n"
        "евро доллар 50\n"
        "btc usd 0.5\n\n"
        "Доступные команды:\n"
        "/start или /help - показать это сообщение\n"
        "/values - показать доступные валюты"
    )
    bot.send_message(message.chat.id, instructions)


@bot.message_handler(commands=['values'])
def send_values(message):
    currencies_text = "Доступные валюты:\n"
    for code, name in AVAILABLE_CURRENCIES.items():
        currencies_text += f"- {code}: {name}\n"

    currencies_text += "\nВы можете использовать как коды (USD, EUR), так и названия (доллар, евро)"
    bot.send_message(message.chat.id, currencies_text)


@bot.message_handler(func=lambda message: True)
def convert_currency(message):
    try:
        # Разбиваем сообщение на части
        parts = message.text.split()

        if len(parts) != 3:
            raise APIException(
                "Неправильный формат ввода.\n"
                "Используйте: <валюта1> <валюта2> <количество>\n"
                "Например: доллар рубль 100"
            )

        base, quote, amount = parts

        # Конвертируем
        result = CryptoConverter.get_price(base, quote, amount)

        # Форматируем результат
        response_text = (
            f"{amount} {base.upper()} = {result} {quote.upper()}\n\n"
            f"Курс: 1 {base.upper()} = {result / float(amount):.2f} {quote.upper()}"
        )

        bot.send_message(message.chat.id, response_text)

    except APIException as e:
        bot.send_message(message.chat.id, f"Ошибка: {e}")
    except Exception as e:
        bot.send_message(message.chat.id, f"Произошла непредвиденная ошибка: {e}")


if __name__ == '__main__':
    print("Бот запущен...")
    bot.polling(none_stop=True)