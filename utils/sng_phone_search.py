from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List

import phonenumbers
import requests
from bs4 import BeautifulSoup
from phonenumbers import carrier, geocoder


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)


@dataclass
class SearchHit:
    title: str
    link: str
    source: str


@dataclass
class PhoneLookupResult:
    input_phone: str
    international: str
    country: str
    operator: str
    region: str
    possible: bool
    valid: bool
    hits: List[SearchHit]


def _timeout() -> int:
    raw = os.getenv("REQUEST_TIMEOUT", "12")
    return int(raw) if raw.isdigit() else 12


def normalize_phone(value: str) -> str:
    cleaned = re.sub(r"[^\d+]", "", value.strip())
    if cleaned.startswith("8") and len(cleaned) == 11:
        cleaned = "+7" + cleaned[1:]
    if not cleaned.startswith("+"):
        cleaned = "+" + cleaned
    return cleaned


def phone_meta(phone: str) -> PhoneLookupResult:
    parsed = phonenumbers.parse(phone, None)
    international = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    country = geocoder.description_for_number(parsed, "ru") or "Не определено"
    operator = carrier.name_for_number(parsed, "ru") or "Не определен"
    region = geocoder.description_for_number(parsed, "ru") or "Не определен"
    possible = phonenumbers.is_possible_number(parsed)
    valid = phonenumbers.is_valid_number(parsed)
    return PhoneLookupResult(
        input_phone=phone,
        international=international,
        country=country,
        operator=operator,
        region=region,
        possible=possible,
        valid=valid,
        hits=[],
    )


def _extract_google(html: str) -> List[SearchHit]:
    soup = BeautifulSoup(html, "html.parser")
    items: List[SearchHit] = []
    for g in soup.select("div.g"):
        a = g.select_one("a")
        h3 = g.select_one("h3")
        if not a or not h3:
            continue
        link = a.get("href", "").strip()
        title = h3.get_text(strip=True)
        if link and title:
            items.append(SearchHit(title=title, link=link, source="Google"))
    return items


def _extract_yandex(html: str) -> List[SearchHit]:
    soup = BeautifulSoup(html, "html.parser")
    items: List[SearchHit] = []
    for el in soup.select("li.serp-item"):
        title_el = el.select_one("h2 a")
        if not title_el:
            continue
        title = title_el.get_text(strip=True)
        link = title_el.get("href", "").strip()
        if link and title:
            items.append(SearchHit(title=title, link=link, source="Yandex"))
    return items


def _request(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=_timeout())
    response.raise_for_status()
    return response.text


def search_phone_mentions(phone: str, limit: int = 10) -> List[SearchHit]:
    queries = [
        f"https://www.google.com/search?q={phone}",
        f"https://www.google.com/search?q={phone}+site:vk.com",
        f"https://www.google.com/search?q={phone}+site:ok.ru",
        f"https://www.google.com/search?q={phone}+site:t.me",
        f"https://yandex.ru/search/?text={phone}",
    ]
    hits: List[SearchHit] = []
    seen = set()

    for url in queries:
        try:
            html = _request(url)
            parsed = _extract_yandex(html) if "yandex.ru" in url else _extract_google(html)
            for item in parsed:
                key = (item.title.lower(), item.link.lower())
                if key in seen:
                    continue
                seen.add(key)
                hits.append(item)
                if len(hits) >= limit:
                    return hits
        except requests.RequestException:
            continue
    return hits


def lookup_phone(phone_raw: str) -> PhoneLookupResult:
    normalized = normalize_phone(phone_raw)
    result = phone_meta(normalized)
    result.hits = search_phone_mentions(normalized, limit=10)
    return result
