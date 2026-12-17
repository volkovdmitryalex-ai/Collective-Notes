"""Точка входа: запуск Telegram-бота.

Запуск:
    python main.py
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand

from bot.config import get_bot_token
from bot.database import init_db
from bot.handlers import get_main_router

# Команды, которые будут видны в меню Telegram (кнопка "Меню" рядом с полем ввода)
BOT_COMMANDS = [
    BotCommand(command="start", description="Запустить бота"),
    BotCommand(command="add", description="Добавить задачу"),
    BotCommand(command="list", description="Показать все задачи"),
    BotCommand(command="list_csv", description="Скачать задачи файлом CSV"),
    BotCommand(command="help", description="Справка"),
]


async def main(token: str) -> None:
    """Создаёт бота, подключает обработчики и запускает опрос Telegram."""
    # Создаём таблицу tasks, если её ещё нет
    init_db()

    # parse_mode=HTML позволяет использовать <b>, <i> и т.п. в ответах бота
    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # Dispatcher получает сообщения от Telegram и передаёт их обработчикам
    dispatcher = Dispatcher()
    dispatcher.include_router(get_main_router())

    # Показываем список команд в меню Telegram
    await bot.set_my_commands(BOT_COMMANDS)

    # Удаляем вебхук (если был) и пропускаем сообщения, накопившиеся пока бот был выключен
    await bot.delete_webhook(drop_pending_updates=True)

    logging.info("Бот запущен. Нажмите Ctrl+C, чтобы остановить.")
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    try:
        bot_token = get_bot_token()
    except RuntimeError as error:
        print(f"Ошибка запуска: {error}")
    else:
        try:
            asyncio.run(main(bot_token))
        except KeyboardInterrupt:
            print("Бот остановлен.")

