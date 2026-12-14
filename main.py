
import os
import logging
import json
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
) if TOKEN else None

dp = Dispatcher()


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🚀 Создать мои итоги",
            callback_data="wrapped"
        )],
        [
            InlineKeyboardButton(
                text="📊 Моя статистика",
                callback_data="stats"
            ),
            InlineKeyboardButton(
                text="🧠 AI-анализ",
                callback_data="ai"
            )
        ],
        [InlineKeyboardButton(
            text="ℹ️ Как это работает",
            callback_data="help"
        )]
    ])


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 <b>Добро пожаловать в Telegram Wrapped!</b>\n\n"
        "Здесь мы соберём историю твоего общения "
        "и превратим её в персональные итоги.\n\n"
        "📂 Для начала нажми кнопку ниже.",
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "wrapped")
async def wrapped(callback):
    await callback.message.answer(
        "🚀 <b>Создаём твои итоги!</b>\n\n"
        "Для начала отправь мне JSON-файл "
        "экспорта переписки Telegram."
    )
    await callback.answer()


@dp.callback_query(F.data == "stats")
async def stats(callback):
    await callback.message.answer(
        "📊 Твоя статистика пока не сформирована.\n"
        "Сначала загрузи историю переписки."
    )
    await callback.answer()


@dp.callback_query(F.data == "ai")
async def ai(callback):
    await callback.message.answer(
        "🧠 AI-анализ появится в следующей версии."
    )
    await callback.answer()


@dp.callback_query(F.data == "help")
async def help_menu(callback):
    await callback.message.answer(
        "ℹ️ <b>Как пользоваться:</b>\n\n"
        "1. Экспортируй историю Telegram в JSON.\n"
        "2. Отправь файл этому боту.\n"
        "3. Получи персональные итоги года."
    )
    await callback.answer()


@dp.message(F.document)
async def receive_file(message: Message):
    document = message.document

    if not document.file_name.lower().endswith(".json"):
        await message.answer("❌ Нужен файл формата JSON.")
        return

    if document.file_size > 20 * 1024 * 1024:
        await message.answer("❌ Файл слишком большой. Максимум 20 МБ.")
        return

    file = await bot.get_file(document.file_id)
    downloaded = await bot.download_file(file.file_path)

    try:
        data = json.load(downloaded)

        if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
            await message.answer(
                "❌ Не удалось распознать экспорт Telegram."
            )
            return

        count = len(data["messages"])

        await message.answer(
            f"✅ <b>Файл получен!</b>\n\n"
            f"📨 Найдено сообщений: {count:,}\n\n"
            "Следующий этап — подробная аналитика."
        )

    except (json.JSONDecodeError, UnicodeDecodeError):
        await message.answer("❌ Ошибка чтения JSON-файла.")

    except Exception:
        logging.exception("Ошибка обработки файла")
        await message.answer("❌ Не удалось обработать файл.")


async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")

    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
