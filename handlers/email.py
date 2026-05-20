from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.sng_email_search import lookup_email

router = Router()


@router.message(Command("email"))
async def email_cmd(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /email user@example.com")
        return

    email = parts[1].strip()
    result = lookup_email(email)

    lines = [f"📧 Email: {result.email}", "", "🔐 Утечки (HIBP):"]
    if result.breaches:
        for b in result.breaches:
            classes = ", ".join(b.data_classes[:6]) if b.data_classes else "n/a"
            lines.append(f"- {b.name} ({b.domain}, {b.breach_date}) [{classes}]")
    else:
        lines.append("- Не найдено или публичный endpoint временно недоступен.")

    lines.extend(["", "🌐 Упоминания в поиске:"])
    if result.web_mentions:
        lines.extend(f"- {link}" for link in result.web_mentions)
    else:
        lines.append("- Нет результатов.")

    await message.answer("\n".join(lines), disable_web_page_preview=True)
