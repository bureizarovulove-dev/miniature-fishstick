from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.sng_photo_search import build_reverse_search_links

router = Router()


@router.message(Command("photo"))
async def photo_cmd(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /photo https://site.com/photo.jpg")
        return

    public_url = parts[1].strip()
    links = build_reverse_search_links(public_url)
    text = (
        f"🖼️ Фото URL: {public_url}\n\n"
        f"Yandex Images:\n{links.yandex_url}\n\n"
        f"Google Lens:\n{links.google_url}\n\n"
        "Откройте ссылки и проверьте совпадения/дубликаты/размеры."
    )
    await message.answer(text, disable_web_page_preview=True)
