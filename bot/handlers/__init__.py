"""Пакет с обработчиками (роутами) бота."""

from aiogram import Router

from bot.handlers import common, tasks


def get_main_router() -> Router:
    """Объединяет все роутеры в один.

    Порядок важен: сообщение проверяется роутерами сверху вниз.
    Роутер tasks содержит обработчик, который ловит все оставшиеся
    сообщения, поэтому он подключается последним.
    """
    main_router = Router(name="main")
    main_router.include_router(common.router)
    main_router.include_router(tasks.router)
    return main_router
