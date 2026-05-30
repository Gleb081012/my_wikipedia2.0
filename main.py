import telebot
import wikipedia
import re
from telebot import types

# Настройка агента, как в вашем коде
wikipedia.set_user_agent("TelegramWordBot/1.0 (contact: glebik.zobia0@gmail.com)")

bot = telebot.TeleBot("8277317394:AAH2K8-ZFdIkj8qKXDnCqbiNgu_v-iP22wk")

def getwiki(s):
    try:
        wikipedia.set_lang("ru")
        
        # Шаг 1: Проверяем, есть ли точное совпадение. Если нет, ищем похожие статьи
        search_results = wikipedia.search(s)
        if not search_results:
            return "❌ Слово не найдено у Глеба в Википедии. Попробуйте другое."
        
        # Берем наиболее подходящую страницу из поиска
        page_title = search_results[0]
        ny = wikipedia.page(page_title)
        
        # Шаг 2: Берем первые 4 предложения (summary) — это работает быстрее и чище, чем парсинг всей статьи
        wikitext = wikipedia.summary(page_title, sentences=4)
        
        # Шаг 3: Очистка текста от скобок (ваша логика)
        wikitext = re.sub(r'\([^)]*\)', '', wikitext)
        wikitext = re.sub(r'\[[^\]]*\]', '', wikitext)
        
        # Красиво оформляем ответ
        response = f"📖 *{ny.title}*\n\n{wikitext}"
        return response

    except wikipedia.exceptions.DisambiguationError as e:
        # Если у слова много значений, выводим первые 5 вариантов
        options = "\n".join([f"• {opt}" for opt in e.options[:5]])
        return f"🔍 У этого слова несколько значений. Уточните ваш запрос, выбрав одно из них:\n\n{options}"
        
    except wikipedia.exceptions.PageError:
        return "❌ Страница не найдена. Попробуйте сформулировать запрос по другому."
        
    except Exception as e:
        return "⚠️ Произошла неожиданная ошибка при поиске."

# Команда /start с добавлением кнопки для удобства
@bot.message_handler(commands=["start"])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn = types.KeyboardButton("💡 Как пользоваться?")
    markup.add(btn)
    
    bot.send_message(
        message.chat.id, 
        "Привет! Отправь мне любое слово, и я найду его значение у Глеба в Википедии. 🧐", 
        reply_markup=markup,
        parse_mode="Markdown"
    )

# Обработка текстовых сообщений
@bot.message_handler(content_types=["text"])
def handle_text(message):
    if message.text == "💡 Как пользоваться?":
        bot.send_message(message.chat.id, "Просто отправьте мне слово или фразу (например: *Шкаф* или *Ясная погода*), и я пришлю значеие.")
        return

    # Показываем пользователю визуальный статус, что бот «печатает» ответ
    bot.send_chat_action(message.chat.id, 'typing')
    
    answer = getwiki(message.text)
    
    # Отправляем ответ с поддержкой форматирования Markdown (для ссылок и жирного текста)
    bot.send_message(message.chat.id, answer, parse_mode="Markdown", disable_web_page_preview=False)

bot.polling(none_stop=True, interval=0)
