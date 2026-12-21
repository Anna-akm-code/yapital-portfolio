"""Recompute ranks from vectors and aggregate the historical slide audit."""

import json
from collections import Counter
from decimal import Decimal
from importlib.resources import files

from .references import Brief, fixture, rank_frozen, rank_live, retrieve


def historical():
    data = json.loads(files("yapital").joinpath("data/finland.json").read_bytes())
    summary = {}
    for arm in ("baseline", "research"):
        group = data[arm]
        stages = group["stages"].values()
        audit = group["audit"]
        summary[arm] = {
            "tokens": sum(s["input_tokens"] + s["output_tokens"] for s in stages),
            "estimated_usd": format(sum(Decimal(s["usd"]) for s in stages), ".8f"),
            "elapsed_seconds": group["seconds"],
            "slides": sum(group["slides"]),
            "flags": sum(group["flags"]),
            "covered": list(audit.values()).count("covered"),
            "evaluated": len(audit),
        }
    labels = data["labels"]
    for row in labels:
        if row["source"] is not None and row["source"] not in data["evidence"]:
            raise ValueError("Invalid source ID")
    summary["claims"] = dict(Counter(row["status"] for row in labels))
    summary["linked"] = sum(row["source"] is not None for row in labels)
    return summary


def evaluate(native=False):
    data = fixture()
    rank = rank_live if native else rank_frozen
    rows = []
    for case in data["cases"]:
        brief = Brief(idea=case["idea"], sources=data["sources"])
        top = retrieve(brief, rank)[0]
        rows.append(
            {
                "query": brief.idea,
                "expected": case["expected"],
                "actual": top.id,
                "score": round(float(next(iter(rank([brief.idea, top.text])))[1]), 4),
            }
        )
    hits = sum(row["expected"] == row["actual"] for row in rows)
    return {
        "mode": "native" if native else "frozen",
        "hits": hits,
        "queries": rows,
        "historical": historical(),
    }
