import asyncio
import logging
import pandas as pd
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession

# Настройки
API_TOKEN = '8693657849:AAFsgkXi8eG1hvN847XGjVv6K7LZTxIx6RM'
# Если все еще есть проблемы с сетью, раскомментируйте строку ниже и вставьте прокси
# session = AiohttpSession(proxy="http://proxy_url:port") 
# bot = Bot(token=API_TOKEN, session=session)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

def search_in_excel(query):
    try:
        # Читаем файл каждый раз (чтобы данные были актуальными без перезагрузки бота)
        df = pd.read_excel('data.xlsx')
        
        # Очистка данных: убираем лишние пробелы в названиях колонок
        df.columns = df.columns.str.strip().str.lower()
        
        query = str(query).lower().strip()
        
        # Поиск: проверяем, содержится ли запрос в колонке 'название'
        # na=False игнорирует пустые ячейки
        mask = df['название'].str.lower().str.contains(query, na=False)
        results = df[mask]
        
        if not results.empty:
            response_lines = ["🔍 Вот что удалось найти:"]
            
            # Итерируемся по всем найденным строкам (учитываем дубликаты)
            for _, row in results.iterrows():
                name = row['название']
                price = row['цена']
                response_lines.append(f"✅ {name} — 💰 {price}")
            
            return "\n".join(response_lines)
        else:
            return f"❌ По запросу «{query}» ничего не найдено."
            
    except FileNotFoundError:
        return "⚠️ Ошибка: Файл 'data.xlsx' не найден."
    except Exception as e:
        logging.error(f"Search error: {e}")
        return "🛠 Произошла ошибка при поиске. Проверьте формат таблицы."

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Пришлите название товара, и я найду все совпадения в базе!")

@dp.message(F.text)
async def handle_search(message: types.Message):
    # Бот будет отвечать на каждое текстовое сообщение постоянно
    result = search_in_excel(message.text)
    
    # Если результат слишком длинный (в таблице ОЧЕНЬ много дублей), 
    # разбиваем сообщение, чтобы Telegram не выдал ошибку (лимит 4096 символов)
    if len(result) > 4000:
        for x in range(0, len(result), 4000):
            await message.answer(result[x:x+4000])
    else:
        await message.answer(result)

async def main():
    print("Бот запущен и готов к работе...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен.")