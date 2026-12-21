"""Request-local retrieval. Public and historical examples share the same primitives."""

import json
import math
import os
import re
from importlib.resources import files
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from .research import MODEL, REVISION
from .research.search import chunks, embed, nearest
from .research.weights import DIGESTS, verified


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Brief(Strict):
    idea: str = Field(min_length=1, max_length=5000)
    sources: str = Field(default="", max_length=12000)


class Passage(Strict):
    id: str
    text: str


def passages(text):
    seen = set()
    for section in re.split(r"\n[ \t\r]*\n", text):
        for window in chunks(section):
            for start in range(0, len(window), 600):
                piece = window[start : start + 600].strip()
                if piece and piece not in seen:
                    seen.add(piece)
                    if len(seen) > 48:
                        raise ValueError("Too many passages")
                    yield Passage(id=f"p{len(seen)}", text=piece)


def model_path():
    return Path(os.getenv("YAPITAL_MODEL_DIR", "data/model"))


def download():
    from huggingface_hub import snapshot_download

    folder = model_path()
    if not verified(folder):
        snapshot_download(MODEL, revision=REVISION, local_dir=folder, allow_patterns=list(DIGESTS))
    if not verified(folder):
        raise ValueError("Encoder verification failed")


def fixture():
    return json.loads(files("yapital").joinpath("data/vectors.json").read_bytes())


def rank_live(texts):
    vectors = embed(model_path(), texts, batch_size=4)
    return nearest(vectors[1:], vectors[:1], 3)


def rank_frozen(texts):
    """Exact cosine replay over known fixtures only. No fallback for unseen text."""
    vectors = fixture()["vectors"]
    if any(text not in vectors for text in texts):
        raise ValueError("Unknown input. Install the semantic extra and use live retrieval.")
    query, *rows = (vectors[t] for t in texts)
    if any(
        len(v) != 384 or not math.isclose(math.hypot(*v), 1, abs_tol=0.0001) for v in [query, *rows]
    ):
        raise ValueError("Expected normalized 384-dimensional vectors")
    scores = [sum(a * b for a, b in zip(query, row, strict=True)) for row in rows]
    return sorted(enumerate(scores), key=lambda x: -x[1])[:3]


def retrieve(brief, rank=rank_live):
    if not brief.sources:
        return []
    rows = list(passages(brief.sources))
    if not rows:
        raise ValueError("No passages")
    scores = rank([brief.idea, *(r.text for r in rows)])
    hits = [rows[i] for i, score in scores if 0 <= i < len(rows) and score >= 0.18]
    if not hits:
        raise ValueError("No matching material. Change the brief before generation.")
    return hits
