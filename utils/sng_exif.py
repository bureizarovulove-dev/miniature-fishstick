from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import exifread


@dataclass
class ExifInfo:
    datetime_original: Optional[str]
    gps_lat: Optional[float]
    gps_lon: Optional[float]

    @property
    def has_gps(self) -> bool:
        return self.gps_lat is not None and self.gps_lon is not None


def _to_float(values) -> float:
    d, m, s = values
    return float(d.num / d.den) + float(m.num / m.den) / 60 + float(s.num / s.den) / 3600


def _extract_gps(tags) -> Tuple[Optional[float], Optional[float]]:
    lat_tag = tags.get("GPS GPSLatitude")
    lon_tag = tags.get("GPS GPSLongitude")
    lat_ref = str(tags.get("GPS GPSLatitudeRef", "N"))
    lon_ref = str(tags.get("GPS GPSLongitudeRef", "E"))

    if not lat_tag or not lon_tag:
        return None, None

    lat = _to_float(lat_tag.values)
    lon = _to_float(lon_tag.values)
    if lat_ref.upper() == "S":
        lat = -lat
    if lon_ref.upper() == "W":
        lon = -lon
    return lat, lon


def extract_exif(file_path: str) -> ExifInfo:
    with open(file_path, "rb") as f:
        tags = exifread.process_file(f, details=False)
    dt = str(tags.get("EXIF DateTimeOriginal", "")) or None
    lat, lon = _extract_gps(tags)
    return ExifInfo(datetime_original=dt, gps_lat=lat, gps_lon=lon)
