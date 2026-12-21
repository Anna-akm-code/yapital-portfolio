"""Collect an allowlisted bibliography. Keep complete source responses local."""

import hashlib
import html
import json
import re
import time
import unicodedata
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

import httpx
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .sources import LUKE_ITEM, NOTES


def clean(text: str) -> str:
    return " ".join(
        unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]*>", " ", text))).split()
    )


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    doi: str = Field(pattern=r"^10\.[0-9]{4,9}/[a-z0-9.()/_-]+$", max_length=140)
    title: str = Field(min_length=8, max_length=500)
    year: int = Field(ge=1800, le=2100)
    abstract: str = Field(max_length=40000)

    @field_validator("doi", mode="before")
    @classmethod
    def canonical(cls, v):
        return v.strip().lower().removeprefix("https://doi.org/") if isinstance(v, str) else v

    @field_validator("title", "abstract", mode="before")
    @classmethod
    def normalized(cls, v):
        return clean(v) if isinstance(v, str) else v

    @property
    def url(self):
        return "https://doi.org/" + quote(self.doi, safe="/()")


def normalize(raw: dict) -> Source:
    m = raw["message"]
    return Source(
        doi=m["DOI"],
        title=m["title"][0],
        year=m["published"]["date-parts"][0][0],
        abstract=m.get("abstract", ""),
    )


def fetch(client, url, path):
    for attempt in range(3):
        response = client.get(url)
        if response.status_code not in (429, 502, 503, 504) or attempt == 2:
            response.raise_for_status()
            break
        time.sleep(2 ** (attempt + 1))
    data = response.json()
    record = {
        "request": {"method": "GET", "url": str(response.request.url)},
        "status": response.status_code,
        "collected_utc": datetime.now(UTC).isoformat(),
        "sha256": hashlib.sha256(response.content).hexdigest(),
        "response": data,
    }
    path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    return record


def records(root: Path, refresh=False):
    root.mkdir(parents=True, exist_ok=True)
    with httpx.Client(
        timeout=35, headers={"User-Agent": "YapitalResearch/1.0 (small curated bibliography)"}
    ) as client:
        for doi, (match, *_) in NOTES.items():
            path = root / (hashlib.sha256(doi.encode()).hexdigest() + ".json")
            if refresh or not path.exists():
                fetch(client, "https://api.crossref.org/works/" + doi, path)
                time.sleep(1)
            rec = json.loads(path.read_bytes())
            work = normalize(rec["response"])
            if work.doi != doi or match not in work.title.lower():
                raise ValueError(f"Bibliography mismatch for {doi}")
            # Luke hosts the same Finnish dissertation. Link it instead of double counting.
            if doi == "10.23986/afsci.72611":
                alias = root / "luke.json"
                if refresh or not alias.exists():
                    fetch(
                        client, "https://jukuri.luke.fi/server/api/core/items/" + LUKE_ITEM, alias
                    )
                item = json.loads(alias.read_bytes())
                if (
                    item["response"]["id"] != LUKE_ITEM
                    or match not in item["response"]["name"].lower()
                ):
                    raise ValueError("Unexpected institutional record")
                rec["institutional_copy"] = item["request"]["url"]
            yield work, rec
