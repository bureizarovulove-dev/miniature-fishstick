from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.sng_username_search import check_username

router = Router()


@router.message(Command("username"))
async def username_cmd(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /username nickname")
        return

    username = parts[1].strip().lstrip("@")
    checks = check_username(username)

    found = [c for c in checks if c.exists]
    missing = [c for c in checks if not c.exists]

    lines = [f"👤 Username: @{username}", "", "✅ Найденные профили:"]
    if found:
        for item in found:
            lines.append(f"- {item.platform}: {item.url} (HTTP {item.status})")
    else:
        lines.append("- Совпадения не найдены.")

    lines.extend(["", "❌ Не найдено/ограничено:"])
    for item in missing:
        status = item.status if item.status else "ERR"
        lines.append(f"- {item.platform}: HTTP {status}")

    await message.answer("\n".join(lines), disable_web_page_preview=True)
