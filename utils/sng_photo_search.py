from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ReverseImageLinks:
    yandex_url: str
    google_url: str


def build_reverse_search_links(public_image_url: str) -> ReverseImageLinks:
    image_url = public_image_url.strip()
    return ReverseImageLinks(
        yandex_url=f"https://yandex.ru/images/search?rpt=imageview&url={image_url}",
        google_url=f"https://lens.google.com/uploadbyurl?url={image_url}",
    )
