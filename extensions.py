import json
import requests
from config import TOKEN


class APIException(Exception):
    """Исключение для обработки ошибок API"""
    pass


class CryptoConverter:
    @staticmethod
    def get_price(base: str, quote: str, amount: str) -> float:
        """
        Конвертирует валюту

        Args:
            base: валюта для конвертации (например, 'USD')
            quote: валюта, в которую конвертировать (например, 'RUB')
            amount: количество конвертируемой валюты

        Returns:
            float: результат конвертации
        """
        try:
            amount = float(amount)
        except ValueError:
            raise APIException(f"Не удалось обработать количество '{amount}'. Введите число.")

        if amount <= 0:
            raise APIException("Количество должно быть больше 0")

        # Приводим к стандартным обозначениям
        base = base.upper()
        quote = quote.upper()

        # Словарь соответствия русских названий к кодам валют
        currency_map = {
            'ДОЛЛАР': 'USD', 'USD': 'USD',
            'ЕВРО': 'EUR', 'EUR': 'EUR',
            'РУБЛЬ': 'RUB', 'RUB': 'RUB',
            'BTC': 'BTC', 'ETH': 'ETH'
        }

        # Получаем коды валют
        base_code = currency_map.get(base)
        quote_code = currency_map.get(quote)

        if not base_code:
            raise APIException(f"Валюта '{base}' не найдена. Используйте /values для просмотра доступных валют.")

        if not quote_code:
            raise APIException(f"Валюта '{quote}' не найдена. Используйте /values для просмотра доступных валют.")

        if base_code == quote_code:
            raise APIException(f"Невозможно конвертировать одинаковые валюты: {base}")

        # API запрос к CryptoCompare
        url = f"https://min-api.cryptocompare.com/data/price"
        params = {
            'fsym': base_code,
            'tsyms': quote_code,
            'api_key': 'ваш_api_ключ_если_нужен'  # Можно оставить пустым для базового использования
        }

        try:
            response = requests.get(url, params=params)
            data = json.loads(response.text)

            if quote_code in data:
                rate = data[quote_code]
                result = rate * amount
                return round(result, 2)
            else:
                raise APIException(f"Ошибка при получении курса. Проверьте правильность валют.")

        except requests.exceptions.RequestException as e:
            raise APIException(f"Ошибка соединения с API: {e}")
        except json.JSONDecodeError:
            raise APIException("Ошибка обработки данных от API")