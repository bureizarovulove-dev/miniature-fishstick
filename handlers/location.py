from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.sng_exif import extract_exif

router = Router()

BASE_DIR = Path(__file__).resolve().parent.parent
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)


@router.message(Command("location"))
async def location_cmd(message: Message, bot: Bot) -> None:
    if not message.reply_to_message or not message.reply_to_message.photo:
        await message.answer("Ответьте командой /location на сообщение с фото.")
        return

    photo = message.reply_to_message.photo[-1]
    file = await bot.get_file(photo.file_id)
    ext = os.path.splitext(file.file_path or "")[1] or ".jpg"
    local_path = TEMP_DIR / f"{uuid4().hex}{ext}"
    await bot.download_file(file.file_path, destination=local_path)

    try:
        info = extract_exif(str(local_path))
        lines = ["📍 Метаданные фото:"]
        lines.append(f"🕒 Дата/время: {info.datetime_original or 'Нет'}")
        if info.has_gps:
            lat = info.gps_lat
            lon = info.gps_lon
            lines.append(f"🌐 Координаты: {lat:.6f}, {lon:.6f}")
            lines.append(f"Yandex Maps: https://yandex.ru/maps/?pt={lon},{lat}&z=16")
            lines.append(f"Google Maps: https://www.google.com/maps?q={lat},{lon}")
        else:
            lines.append("GPS не найден в EXIF.")
        await message.answer("\n".join(lines), disable_web_page_preview=True)
    except Exception as e:
        await message.answer(f"Не удалось извлечь EXIF: {e}")
    finally:
        if local_path.exists():
            local_path.unlink(missing_ok=True)
