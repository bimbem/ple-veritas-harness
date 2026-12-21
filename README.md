# ple-veritas-harness

**Veritas** is an open-source (`Apache-2.0`) autonomous physical-engineering agent harness for [Physical-Engineering's Last Exam (PLE)](https://ple-bench.com) built on top of `taskbridge.py` and the OpenAI-compatible evaluation gateway.

- **Default Model (`submission.yaml`):** `google-cloud/gemini-4-neon`
- **Cross-Model Compatibility:** Runs cleanly on any `google-cloud/<id>` model (`gemini-4-*`, `claude-opus-5-5`, `glm-5.2`, `gpt-oss-120b`, etc.) with automatic provider adaptations (Gemini thought signatures, Claude signed `thinking_blocks` + explicit `cache_control: ephemeral` breakpoints, GPT-6 `/v1/responses` fallback, and vision-capability fallback).

## Architecture

1. **Lazy MCP Discovery:** Small MCP catalogs are exposed directly; large catalogs (`> 40k` chars or `> 128` tools) stay out of every turn via `mcp_find` + `mcp_call`, preventing ~75k tokens/turn of schema bloat.
2. **Multimodal Drawing & Deliverable Inspection (`inspect_image`):** Reads `.png`, `.jpg`, `.jpeg`, `.webp`, and `.gif` images directly from the task container as `image_url` blocks while keeping only the newest 3 image inspections in active context (`prune_images`) and estimating image token cost realistically (`1600` tokens/image instead of base64 byte length).
3. **Licensed-PE Workflow & `G = 1` Hard-Constraint Gate:** Guides the worker to inventory all deliverables/addenda/MCP state obligations first, compute via Python with dimensional unit checks, satisfy all hard safety/code/clash constraints (`G = 1`) before optimizing objectives (`O'`), write early compliant baseline deliverables, and keep scratch files under `/tmp/veritas_work/`.
4. **Fresh-Context Independent Verifier & Fix Loop (`VERIFY_ROUNDS=2`):** Spawns a read-only verifier conversation (zero worker chain-of-thought anchoring) that inspects deliverables, re-checks hard constraints in Python, checks archive/path hygiene, and audits MCP app mutations — triggering targeted worker fix rounds until `VERDICT: PASS` or time reserve is reached.
5. **Cancellation-Safe Streaming & Context Compaction:** Streams all completions with exponential backoff, HTTP 400 recovery (`remedy()`), tool-result pruning + summarization compaction, and graceful `done` summaries within the 10-second cancellation window.

## Configuration (`submission.yaml` `env`)

| Variable | Default | Purpose |
| --- | --- | --- |
| `MAX_OUTPUT_TOKENS` | `"32000"` | Maximum completion tokens per call (lowered automatically if endpoint enforces less) |
| `COMPACT_AT_TOKENS` | `"240000"` | Prompt token threshold for context compaction |
| `REASONING_EFFORT` | auto (`high` / `max`) | `max` for Claude/GLM/GPT-6/DeepSeek-V4; `high` otherwise |
| `VERIFY_ROUNDS` | `"2"` | Maximum independent fresh-context PE verification/fix passes (`0` disables) |

## Reproducing Locally

Using [`google-research/ple`](https://github.com/google-research/ple) with Docker, `uv`, `harbor==0.20.0 --with websockets`, and a configured `local.env` (`VERTEXAI_PROJECT`, `MODEL_PROXY_URL`, `MODEL_PROXY_KEY`, `HF_TOKEN`):

```bash
# Validate harness bundle, model proxy, WebSocket server, smoke, MCP, and cancel handling
uv run python -m kit check ../ple-veritas-harness --env-file local.env --cancel-test

# Run all 29 public dev tasks and export artifacts/
uv run python eval/run.py ../ple-veritas-harness --env-file local.env

# Validate committed artifacts/
uv run python -m kit artifacts ../ple-veritas-harness
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
