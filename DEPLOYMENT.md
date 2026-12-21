# Deployment and spending controls

[Architecture](ARCHITECTURE.md) · [Dockerfile](Dockerfile) · [Configuration](.env.example) · [Workflow](.github/workflows/ci.yml)

## Local container

```sh
docker build -t yapital-example .
docker run --rm --read-only --tmpfs /tmp:rw,nosuid,size=32m -p 127.0.0.1:8000:8000 yapital-example
```

Open [health](http://127.0.0.1:8000/health), [demo](http://127.0.0.1:8000/demo) or [evaluation](http://127.0.0.1:8000/evaluation). The container runs a non-root FastAPI service with fixed examples and temporary SQLite storage. It needs no credentials, mounted database or external inference. The build downloads Python dependencies and exercises the SDK simulation.

## Live V2 topology

The deployed application runs on a Hetzner host. Caddy terminates HTTPS and forwards the dedicated hostname to a loopback-bound container service. The gateway restricts routes, checks the origin of writes and selects an isolated SQLite workspace from the visitor session. A visitor cannot select a database path. The model stays loaded across requests while the passage vectors and index are scoped to one request.

The gateway maintains the spending ledger separately from visitor workspaces. Reserved capacity covers both model stages. Server checks reject requests that exceed the available balance or rate limits. Generation requires a funded account. Preview runs locally on the server. Workspace expiration does not replenish the budget. See the [product privacy notice](https://yapitalv2.auruby.io/privacy) for data processing and retention.

The release process builds a separate image, checks the downloaded encoder, runs two-topic retrieval and tests the public gateway before switching the V2 service. Persistent state and credentials stay outside the image. [CI](.github/workflows/ci.yml) tests the example package and Docker build on changes. Manual dispatch also runs the native search test. It has read-only repository permissions and no production deployment step.

## Optional paid CLI

Only the `write` subcommand calls OpenAI. Inspect `python -m yapital write --help` first. Set the three blank values from [.env.example](.env.example) in the process environment. Choose a Responses model supporting strict JSON Schema. Supply a conservative rate covering the highest applicable USD per million tokens, including output. Use a provider project with appropriate spending controls. The optional references file needs the semantic installation.

[Budget code](yapital/budget.py) and [generation code](yapital/generation.py) use integer microdollars. Each stage allows a 16,000-byte request, 1,500 output tokens and a 2,048-token overhead margin. At a hypothetical $10 per million tokens the estimate is 2 × 19,548 × 10 = 390,960 microdollars. The caller must pass an explicit `--approve-micros` at least this large. No rate is assumed by default.

One SQLite ledger under the current working directory enforces a cumulative $1 estimate limit. An immediate transaction serializes competing reservations. Completion replaces the hold with a usage estimate. Missing usage or validation failure keeps the hold. A stage overrun pauses the account. Investigate any hold against provider usage before further spending. This is a local estimate dependent on the configured rate, tokenizer overhead and continued use of the same ledger. Provider billing is independent.

The idea and selected passages go to OpenAI, followed by the drafts for review. Requests set `store=False`. Avoid sensitive input, including in shell history. Keep keys, local metadata and wallet files out of source control.
