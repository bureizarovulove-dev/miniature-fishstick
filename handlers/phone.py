from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.sng_phone_search import lookup_phone

router = Router()


@router.message(Command("start"))
async def start_cmd(message: Message) -> None:
    text = (
        "OSINT SNG Bot запущен.\n\n"
        "Команды:\n"
        "/phone +79991234567\n"
        "/username nickname\n"
        "/email user@example.com\n"
        "/photo https://site/image.jpg\n"
        "/location (ответом на фото)"
    )
    await message.answer(text)


@router.message(Command("phone"))
async def phone_cmd(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /phone +79991234567")
        return

    try:
        result = lookup_phone(parts[1])
    except Exception as e:
        await message.answer(f"Ошибка обработки номера: {e}")
        return

    lines = [
        f"📱 Номер: {result.international}",
        f"📍 Страна/регион: {result.country}",
        f"📡 Оператор: {result.operator}",
        f"🗺️ Геозона: {result.region}",
        f"✅ Возможен: {'Да' if result.possible else 'Нет'}",
        f"✅ Валиден: {'Да' if result.valid else 'Нет'}",
        "",
        "🌐 Упоминания в интернете:",
    ]
    if result.hits:
        for hit in result.hits:
            lines.append(f"- [{hit.source}] {hit.title}\n  {hit.link}")
    else:
        lines.append("- Ничего не найдено или выдача ограничена антибот-защитой.")

    lines.append("")
    lines.append("ℹ️ Проверка аккаунтов WhatsApp/Telegram/VK по приватным данным не выполняется без официального API и согласия.")
    await message.answer("\n".join(lines), disable_web_page_preview=True)
