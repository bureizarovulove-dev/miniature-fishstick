from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List

import requests


@dataclass
class UsernameCheck:
    platform: str
    url: str
    exists: bool
    status: int


PLATFORMS: Dict[str, str] = {
    "VK": "https://vk.com/{username}",
    "OK": "https://ok.ru/{username}",
    "Telegram": "https://t.me/{username}",
    "YouTube": "https://www.youtube.com/@{username}",
    "GitHub": "https://github.com/{username}",
    "Instagram": "https://www.instagram.com/{username}",
    "TikTok": "https://www.tiktok.com/@{username}",
    "Twitter/X": "https://x.com/{username}",
    "Twitch": "https://www.twitch.tv/{username}",
    "Pikabu": "https://pikabu.ru/@{username}",
    "Habr": "https://habr.com/ru/users/{username}",
    "DTF": "https://dtf.ru/u/{username}",
    "VC.ru": "https://vc.ru/u/{username}",
    "RuTube": "https://rutube.ru/channel/{username}",
    "Yandex.Dzen": "https://dzen.ru/{username}",
    "Steam": "https://steamcommunity.com/id/{username}",
    "Discord (invite/profile page)": "https://discord.com/users/{username}",
}


def _timeout() -> int:
    raw = os.getenv("REQUEST_TIMEOUT", "12")
    return int(raw) if raw.isdigit() else 12


def check_username(username: str) -> List[UsernameCheck]:
    headers = {"User-Agent": "Mozilla/5.0"}
    results: List[UsernameCheck] = []
    clean = username.strip().lstrip("@")

    for platform, template in PLATFORMS.items():
        url = template.format(username=clean)
        try:
            resp = requests.get(url, headers=headers, timeout=_timeout(), allow_redirects=True)
            code = resp.status_code
            exists = code in (200, 301, 302)
            results.append(UsernameCheck(platform=platform, url=url, exists=exists, status=code))
        except requests.RequestException:
            results.append(UsernameCheck(platform=platform, url=url, exists=False, status=0))
    return results
