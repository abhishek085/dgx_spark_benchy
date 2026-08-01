# Contributing to dgx_spark_benchy

Thanks for your interest! This project is open-source precisely because DGX Spark benchmarks shouldn't live in silos — they should be a community resource.

## What kinds of contributions we want

### Model benchmarks (⭐ highest impact)

Run existing models through the suite and add them to the leaderboard:

1. Start your model server at a known endpoint (vLLM, llama.cpp, SGLang — any OpenAI-compatible `/v1/chat/completions`)
2. Run the six benchmark stages:
   ```bash
   ./spark_bench_plus.py eval --label your-model --model your-model-id --endpoint http://localhost:PORT/v1
   ./spark_bench_plus.py capacity --label your-model --model your-model-id --endpoint http://localhost:PORT/v1 --profiles orchestrator,coding_agent,chat_agent
   ./spark_bench_plus.py hermes --label your-model --model your-model-id --endpoint http://localhost:PORT/v1 --concurrency auto
   ./spark_bench_plus.py speed --label your-model --model your-model-id --endpoint http://localhost:PORT/v1 --contexts 4096,32768,65536
   ./spark_bench_plus.py checks --label your-model --model your-model-id --endpoint http://localhost:PORT/v1
   ```
3. Rebuild the leaderboard:
   ```bash
   ./leaderboard.py --write
   ./model_wiki.py --write
   ```
4. The new model's row will appear automatically in `results/LEADERBOARD.html`, `results/LEADERBOARD.md`, and `results/MODEL_WIKI.md`

No need to commit the CSV or per-run markdown files (they're gitignored). Just open a PR with your updated `results/LEADERBOARD.md`, `results/LEADERBOARD.html`, and `results/MODEL_WIKI.md`, and we can review the numbers together.

### Workload profiles

Add new `agent_profiles.py` profiles that match your real use case. Each profile is a list of tasks with expected outputs and grading rules. See `profiles/example_custom_profile.json` for the format.

### Eval scenarios

Add new 22-scenario eval domains. The scenarios in `eval_scenarios.py` are hand-written — if you've got a scenario that's missing (e.g., multilingual reasoning, math reasoning, code review), add it.

### Documentation and bug fixes

Always welcome. If something in the README or methodology docs is unclear, or a benchmark stage produces unexpected results on your setup, file an issue or submit a fix.

## Setting up a dev environment

This project uses Python 3.10+ with **stdlib only**. No `pip install` required for the core benchmark tools.

```bash
python3 -m venv .venv
source .venv/bin/activate
# No pip install needed — stdlib only
python3 spark_bench_plus.py --help
```

The only external dependency is for the leaderboard HTML generator, which uses Python's built-in `html` and `csv` modules — nothing external.

## Commit conventions

No strict convention required, but:
- Prefix feature commits with `feat:` or `docs:` or `fix:`
- Write meaningful one-line summaries
- Reference the model name in bench commits (e.g., `feat: add Qwen3.6-35B eval results`)

## Questions?

Open an issue and label it with the type of help you need. Happy benchmarking!
