"""Exercise the actual SDK request/response path without a network or secrets."""

import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import openai

if int(openai.__version__.split(".")[0]) >= 3:
    import httpx2 as http
else:
    import httpx as http

from .budget import Wallet
from .generation import generate
from .references import Brief, fixture, rank_frozen


def offline_client(handler):
    return openai.OpenAI(
        api_key="offline",
        base_url="https://offline.invalid/v1",
        max_retries=0,
        timeout=10,
        http_client=http.Client(transport=http.MockTransport(handler)),
    )


def respond(request):
    body = json.loads(request.content)
    data = json.loads(body["input"])
    passages = data["passages"]
    if body["text"]["format"]["name"] == "Drafts":
        fact = passages[0]["text"] if passages else data["idea"]
        result = {
            "drafts": [
                prefix + fact for prefix in ("In brief: ", "Did you know? ", "A quick guide. ")
            ]
        }
    else:
        result = {
            "claims": [
                {
                    "draft": i,
                    "excerpt": p["text"],
                    "status": "supported",
                    "passage_id": p["id"],
                    "quote": p["text"],
                }
                for p in passages[:1]
                for i in range(3)
            ]
        }
    return http.Response(
        200,
        json={
            "id": "resp_demo",
            "object": "response",
            "created_at": 1,
            "status": "completed",
            "model": "fixture",
            "output": [
                {
                    "type": "message",
                    "id": "msg_demo",
                    "role": "assistant",
                    "status": "completed",
                    "content": [
                        {"type": "output_text", "text": json.dumps(result), "annotations": []}
                    ],
                }
            ],
            "usage": {"input_tokens": 80, "output_tokens": 20, "total_tokens": 100},
        },
    )


def demo(case=0):
    data = fixture()
    brief = Brief(idea=data["cases"][case]["idea"], sources=data["sources"])
    with TemporaryDirectory() as folder, offline_client(respond) as client:
        wallet = Wallet(Path(folder) / "demo.sqlite", 100_000)
        return {
            "mode": "simulated",
            "idea": brief.idea,
            **generate(brief, client, "fixture", wallet, Decimal(1), 50_000, rank_frozen),
        }
