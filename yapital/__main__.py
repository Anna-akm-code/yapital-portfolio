import argparse
import json
import os
from decimal import Decimal
from pathlib import Path

from .evaluation import evaluate
from .references import Brief, download, model_path, retrieve
from .replay import demo


def main():
    parser = argparse.ArgumentParser(description="Yapital engineering examples")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo").add_argument("--case", type=int, choices=range(4), default=0)
    commands.add_parser("evaluate").add_argument("--native", action="store_true")
    commands.add_parser("download", help="Fetch pinned encoder from Hugging Face")
    commands.add_parser("collect", help="Fetch and rank the historical bibliography")
    for name in ("preview", "write"):
        sub = commands.add_parser(name)
        sub.add_argument("--idea", required=True)
        sub.add_argument("--references", type=Path, required=name == "preview")
        if name == "write":
            sub.add_argument(
                "--approve-micros",
                type=int,
                required=True,
                help="Paid call ceiling in microdollars",
            )
    args = parser.parse_args()
    match args.command:
        case "demo":
            result = demo(args.case)
        case "evaluate":
            result = evaluate(args.native)
        case "download":
            download()
            result = {"verified": True}
        case "collect":
            from .research import QUESTION
            from .research.collect import records
            from .research.search import build, rank

            root = model_path().parent
            if model_path().name != "model":
                parser.error("Use a directory named model for the historical index")
            result = build(root, records(root / "raw"))
            result["ranking"] = rank(root, QUESTION, notes_only=True)
        case _:
            text = ""
            if args.references:
                with args.references.open(encoding="utf-8") as f:
                    text = f.read(12001)
                if len(text) > 12000:
                    parser.error("Reference material exceeds 12,000 characters")
            brief = Brief(idea=args.idea, sources=text)
            if args.command == "preview":
                result = [p.model_dump() for p in retrieve(brief)]
            else:
                from openai import OpenAI

                from .budget import Wallet
                from .generation import generate

                model = os.environ["OPENAI_MODEL"].strip()
                rate = Decimal(os.environ["YAPITAL_MAX_USD_PER_MILLION"])
                if not model or not os.environ.get("OPENAI_API_KEY"):
                    parser.error("Configure a model and API key")
                wallet = Wallet(Path("data/wallet.sqlite"), 1_000_000)
                with OpenAI(
                    base_url="https://api.openai.com/v1", max_retries=0, timeout=60
                ) as client:
                    result = generate(brief, client, model, wallet, rate, args.approve_micros)
    print(json.dumps(result, indent=2))
    if args.command == "evaluate" and result["hits"] != len(result["queries"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
