"""SQLite is authoritative. Rebuild the tiny exact FAISS index from stored vectors."""

import hashlib
import json
import re
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

from . import MODEL, REVISION
from .weights import verified


def chunks(text, limit=75):
    """Bounded word windows. Never join text from different works."""
    words = text.split()
    for i in range(0, len(words), limit):
        yield " ".join(words[i : i + limit])


def passages(work):
    from .sources import NOTES

    _, finding, limit = NOTES[work.doi]
    yield "reading note", finding + " " + limit
    if work.abstract:
        for piece in dict.fromkeys(chunks(work.abstract)):
            yield "abstract", piece


@lru_cache(maxsize=1)
def encoder(folder):
    if not verified(folder):
        raise ValueError("Missing or changed encoder files. Rebuild the research library.")
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(2)
    return SentenceTransformer(
        str(folder), device="cpu", local_files_only=True, trust_remote_code=False
    )


def embed(folder, texts, *, batch_size=32):
    return (
        encoder(folder)
        .encode(texts, normalize_embeddings=True, show_progress_bar=False, batch_size=batch_size)
        .astype("float32")
    )


def build(root, records):
    root = Path(root)
    works = {}
    for work, record in records:
        if work.doi in works and works[work.doi][0] != work:
            raise ValueError("Conflicting records for " + work.doi)
        works[work.doi] = (work, record)
    if not works:
        raise ValueError("No documents")
    rows = []
    for doi, (work, _) in sorted(works.items()):
        for kind, text in passages(work):
            key = hashlib.sha256((doi + "\n" + text).encode()).hexdigest()[:12]
            rows.append((key, doi, kind, text, work.title + " — " + text))
    vectors = embed(root / "model", [x[-1] for x in rows])
    with closing(sqlite3.connect(root / "library.sqlite3")) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute(
            "CREATE TABLE IF NOT EXISTS documents(doi TEXT PRIMARY KEY,title TEXT,year "
            "INT,url TEXT,source TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS chunks(id TEXT PRIMARY KEY,doi TEXT REFERENCES "
            "documents,kind TEXT,text TEXT,embedding_input TEXT,model TEXT,vector "
            "BLOB)"
        )
        db.execute("DELETE FROM chunks")
        db.execute("DELETE FROM documents")
        db.executemany(
            "INSERT INTO documents VALUES(?,?,?,?,?)",
            [(d, w.title, w.year, w.url, json.dumps(meta)) for d, (w, meta) in works.items()],
        )
        db.executemany(
            "INSERT INTO chunks VALUES(?,?,?,?,?,?,?)",
            [
                (*row, MODEL + "@" + REVISION, v.tobytes())
                for row, v in zip(rows, vectors, strict=True)
            ],
        )
    return {"documents": len(works), "chunks": len(rows), "dimensions": vectors.shape[1]}


def words(text):
    return set(re.findall(r"[^\W_]{3,}", text.casefold())) - {
        "does",
        "the",
        "and",
        "for",
        "are",
        "from",
        "have",
        "which",
        "this",
        "that",
        "with",
        "can",
    }


def nearest(matrix, query, count):
    import faiss

    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    scores, indices = index.search(query, min(count, len(matrix)))
    return zip(indices[0], scores[0], strict=True)


def rank(root, question, limit=7, *, notes_only=False):
    import numpy as np

    root = Path(root)
    with closing(
        sqlite3.connect((root / "library.sqlite3").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.row_factory = sqlite3.Row
        rows = [
            dict(r)
            for r in db.execute(
                "SELECT id,doi,title,year,url,kind,text,embedding_input,vector FROM "
                "chunks JOIN documents USING(doi) WHERE model=? AND (?=0 OR "
                "kind='reading note') ORDER BY id",
                (MODEL + "@" + REVISION, int(notes_only)),
            )
        ]
    if not rows:
        raise ValueError("Build the research library with the current encoder first.")
    matrix = np.stack([np.frombuffer(row.pop("vector"), dtype="float32") for row in rows])
    q = embed(root / "model", [question])
    query = words(question)
    keyword = [len(query & words(r["embedding_input"])) for r in rows]

    def unique(ranked):
        hits = {}
        for i, score in ranked:
            row = rows[i]
            hits.setdefault(row["doi"], dict(row, score=round(float(score), 6)))
        return list(hits.values())[:limit]

    return {
        "keyword": unique(sorted(enumerate(keyword), key=lambda p: -p[1])),
        "semantic": unique(nearest(matrix, q, len(rows))),
    }
