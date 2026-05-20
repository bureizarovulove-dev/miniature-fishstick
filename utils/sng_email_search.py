from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List

import requests
from bs4 import BeautifulSoup


@dataclass
class BreachItem:
    name: str
    domain: str
    breach_date: str
    data_classes: List[str]


@dataclass
class EmailLookupResult:
    email: str
    breaches: List[BreachItem]
    web_mentions: List[str]


def _timeout() -> int:
    raw = os.getenv("REQUEST_TIMEOUT", "12")
    return int(raw) if raw.isdigit() else 12


def _extract_links(html: str, limit: int = 8) -> List[str]:
    soup = BeautifulSoup(html, "html.parser")
    out: List[str] = []
    for a in soup.select("a[href]"):
        href = a.get("href", "")
        if href.startswith("http") and href not in out:
            out.append(href)
        if len(out) >= limit:
            break
    return out


def hibp_lookup(email: str) -> List[BreachItem]:
    # Public endpoint that does not require API key.
    url = "https://haveibeenpwned.com/unifiedsearch/" + email
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; osint-sng-bot/1.0)",
        "Accept": "application/json",
        "Referer": "https://haveibeenpwned.com/",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=_timeout())
        if resp.status_code == 404:
            return []
        if resp.status_code in (403, 429):
            return []
        resp.raise_for_status()
        data = resp.json()
        breaches = data.get("Breaches", [])
        return [
            BreachItem(
                name=item.get("Name", ""),
                domain=item.get("Domain", ""),
                breach_date=item.get("BreachDate", ""),
                data_classes=item.get("DataClasses", []),
            )
            for item in breaches
        ]
    except requests.RequestException:
        return []


def search_email_mentions(email: str) -> List[str]:
    urls = [
        f"https://www.google.com/search?q={email}",
        f"https://yandex.ru/search/?text={email}",
    ]
    links: List[str] = []
    for url in urls:
        try:
            html = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=_timeout()).text
            for link in _extract_links(html, limit=6):
                if link not in links:
                    links.append(link)
        except requests.RequestException:
            continue
    return links[:10]


def lookup_email(email: str) -> EmailLookupResult:
    return EmailLookupResult(
        email=email.strip(),
        breaches=hibp_lookup(email.strip()),
        web_mentions=search_email_mentions(email.strip()),
    )
