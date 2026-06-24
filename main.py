import requests
import time
import json
TOKEN = "8775352866:AAGNEiwj7Vb9xTICpWKDi0CC993BqaExr3c"
API_KEY = "cur_live_0RpG4ys2bPDwk88ThvQc0xOpZ66tvUJUwSbDzFAV"
BASE_URL = f"https://api.telegram.org/bot{TOKEN}/" #Адреса API Telegram
last_update_id = 0   # останній оброблений апдейт
user_state = {} # словник для збереження вибору користувача
def get_rate(currency):
    time.sleep(1)
    url = f"https://api.currencyapi.com/v3/latest?apikey={API_KEY}&base_currency=UAH"
    response = requests.get(url).json()  # отримає відповідь від сервера у вигляді словника
    rate = response["data"][currency]["value"]  # курс вибраної валюти
    return 1 / rate  # поверне гривні за 1 вибрану валюту

main_keyboard = {  # головне меню з трьома кнопками
    "keyboard": [
        [{"text": "Купити валюту"}, {"text": "Обміняти валюту (UAH)"}, {"text": "Переглянути курс"}]
    ],
    "resize_keyboard": True
}

currency_keyboard = {  # кнопки вибору валюти
    "keyboard": [
        [{"text": "USD"}, {"text": "EUR"}, {"text": "PLN"}]
    ],
    "resize_keyboard": True
}
requests.get(BASE_URL + "getUpdates?offset=-1")  #  Очистить старі апдейти, щоб бот не дублював повідомлення

while True:
    response = requests.get(BASE_URL + f"getUpdates?offset={last_update_id}").json()

    if "result" in response and response["result"]:
        for update in response["result"]:
            chat_id = update["message"]["chat"]["id"]
            text = update["message"]["text"]
            last_update_id = update["update_id"] + 1

            if text == "/start":  # якщо користувач вводить /start
                requests.post(BASE_URL + "sendMessage", data={
                    "chat_id": chat_id,
                    "text": "Привіт! Обери дію 👇",
                    "reply_markup": json.dumps(main_keyboard)
                })

            elif text == "Купити валюту":  # якщо вибрав купівлю
                user_state[chat_id] = {"action": "buy"}
                requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": "Вибери валюту 👇", "reply_markup": json.dumps(currency_keyboard)})

            elif text == "Обміняти валюту (UAH)":  # якщо вибрав обмін
                user_state[chat_id] = {"action": "sell"}
                requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": "Вибери валюту 👇", "reply_markup": json.dumps(currency_keyboard)})

            elif text == "Переглянути курс":  # якщо вибрав перегляд курсу
                url = f"https://api.currencyapi.com/v3/latest?apikey={API_KEY}&base_currency=UAH"
                response = requests.get(url).json()
                usd = 1 / response["data"]["USD"]["value"]
                eur = 1 / response["data"]["EUR"]["value"]
                pln = 1 / response["data"]["PLN"]["value"]

                reply = (
                    f"📊 Поточний курс:\n"
                    f"1 USD = {usd:.2f} UAH\n"  # округлення до 2 знаків після коми
                    f"1 EUR = {eur:.2f} UAH\n"  # округлення до 2 знаків після коми
                    f"1 PLN = {pln:.2f} UAH"  # округлення до 2 знаків після коми
                )

                requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": reply, "reply_markup": json.dumps(main_keyboard)}) # надішле курс

            elif text in ["USD", "EUR", "PLN"]:  # якщо вибрав валюту
                if chat_id in user_state and "action" in user_state[chat_id]:
                    user_state[chat_id]["currency"] = text
                    requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": "Введи суму:"})

            elif text.isdigit():
                if chat_id in user_state and "currency" in user_state[chat_id]:
                    amount = int(text)
                    action = user_state[chat_id]["action"]
                    currency = user_state[chat_id]["currency"]
                    rate = get_rate(currency)

                    if action == "buy":  # якщо купівля
                        result = amount * rate  # порахує гривні
                        reply = f"Щоб купити {amount} {currency}, потрібно {result:.2f} UAH"
                    else:  # якщо обмін гривні
                        result = amount / rate  # порахує валюту
                        reply = f"За {amount} UAH ти отримаєш {result:.2f} {currency}"

                    requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": reply, "reply_markup": json.dumps(main_keyboard)})
                    user_state.pop(chat_id)

            else:
                requests.post(BASE_URL + "sendMessage", data={"chat_id": chat_id, "text": "Обери дію 👇", "reply_markup": json.dumps(main_keyboard)})

    time.sleep(2)