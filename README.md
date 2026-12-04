<p align="center">
  <img src="assets/logo.svg" width="120" alt="dgx_spark_benchy logo" />
</p>

<h1 align="center">dgx_spark_benchy</h1>
<p align="center"><i>by the Nokast community</i></p>

<p align="center">
  A benchmark for local LLMs on a single NVIDIA DGX Spark — not "what's the tokens/sec number,"
  but <b>which model should I actually run</b>: how much can it handle, how fast is it under
  real load, how many people can share it, and does it work at all for an agent that uses tools?
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square&logo=python"></a>
  <a href="https://github.com/abhishek085/dgx_spark_benchy/blob/main/LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green?style=flat-square"></a>
  <a href="https://github.com/abhishek085/dgx_spark_benchy/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/abhishek085/dgx_spark_benchy?style=flat-square&logo=github"></a>
  <a href="https://github.com/abhishek085/dgx_spark_benchy/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/abhishek085/dgx_spark_benchy?style=flat-square"></a>
</p>

---

## What this is, in plain terms

If you own a DGX Spark and are trying to pick a model to run on it — for coding help, a personal
agent, or just chat — the usual benchmark numbers don't answer the questions that actually matter
day to day:

- How big a document can I actually hand it before it breaks?
- How fast does it feel once it's talking?
- If two or three people (or agent sessions) use it at once, does it fall over?
- Can it reliably call tools/functions, or does it just talk about calling them?

This project answers those by actually running each model on a real DGX Spark, sending it real
requests under real load, and reporting what happened — not vendor marketing numbers, not a
single-request benchmark that ignores what happens under concurrency.

**Scope:** this is a single-machine benchmark. Everything here runs on one DGX Spark box (128GB
unified memory, one GB10 chip). If you're clustering multiple Sparks together, there's one
optional command for that (`interconnect`) and it's the only piece that doesn't apply otherwise.

**Keywords:** NVIDIA DGX Spark benchmark, GB10 benchmark, LLM inference benchmark, local LLM benchmark, agent benchmark, tool-calling benchmark, concurrency benchmark, GPTQ quantization benchmark, FP4 benchmark, GGUF benchmark, local AI benchmark, personal AI agent benchmark, model comparison, inference speed, TTFT, decode speed, vLLM benchmark, llama.cpp benchmark

👉 **[Live leaderboard](https://abhishek085.github.io/dgx_spark_benchy/)** — same page, hosted via
GitHub Pages, no cloning required.
👉 **[results/LEADERBOARD.html](results/LEADERBOARD.html)** — the actual numbers, one row per
model, plain-language columns.
👉 **[results/MODEL_WIKI.md](results/MODEL_WIKI.md)** — which models are worth trying, whether
NVIDIA/Hugging Face/Unsloth specifically recommend them for this hardware, and what's queued to
test next.
👉 **[results/DETAILED_LEADERBOARD.md](results/DETAILED_LEADERBOARD.md)** — the vLLM-benchmark-style
detail view: server version, the literal serve command, context length, output-token cap, and
per-concurrency-level p50/p95 TTFT and inter-token latency, not just the composite scores.
👉 **[METHODOLOGY.md](METHODOLOGY.md)** — exactly how every number is measured, with real example
commands and output.

## Latest results

20 models benchmarked so far on this box (the leaderboard shows one row per model — publisher
duplicates of the same underlying release, and lower-scoring `-nothink`/`-boosted` serving
variants, are folded into whichever scored highest for that variant; a reasoning model's
thinking-on and thinking-off entries are always kept as separate rows, since those are genuinely
different, both-real ways to run it). Right now:

- **🏆 No.1 overall quality:** `nvidia/Qwen3.6-35B-A3B-NVFP4` (thinking disabled) — LocalScore 92.0/100
- **🤖 No.1 for a personal-agent harness:** `nvidia/Qwen3.6-27B-NVFP4` (thinking disabled) — Hermes Score 82.1/100
- **🆕 Newest entry (2026-12-04):** `Qwen/Qwen4-35B-A3B-FP8`, Qwen's new hybrid-attention MoE in
  its official FP8 build, served with vLLM's own Qwen4 image and DGX Spark recipe at the full 262K
  context. **LocalScore 83.4/100 (No.9 overall)** with reasoning on, 73.3 with it off. **Hermes
  Score 79.0 (tied No.4) with reasoning off**, 66.7 with it on. Reasoning off holds 35 tok/s even at
  128K tokens of context (96% stability, the best on the board). Starred for MTP speculative
  decoding. The full-precision BF16 original was tested first and replaced: it only fit at 32K
  context and scored lower on 3 of 4 headline numbers. Details in [METHODOLOGY.md](METHODOLOGY.md).
- **Previous entry (2026-11-28):** `thinkingmachines/Inkling-2-Mini`: LocalScore 85.5 (No.3), Hermes
  Score 49.3; starred for DSpark speculative decoding.

**Methodology headline (2026-08-16):** a transcript-first audit found that three models —
`RedHatAI/Muse-Glimmer-30B-NVFP4`, `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4`, and
`nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4` — were all silently scoring near-zero on
plain-text-graded domains (`instruction`, `structured`, and others) despite frequently getting the
actual task right. The cause: each model reasons visibly before answering, but had no matching
vLLM reasoning-parser configured, so that visible chain-of-thought text was landing in the graded
answer instead of being separated out — a correct final answer buried in a wall of reasoning still
fails an "output ONLY X" check. Two of the three (both Nemotrons) had a real fix available — vLLM
ships an official `nemotron_v3` parser this project simply wasn't pointed at; the third
(Muse-Glimmer, a fully custom chat template with no matching vLLM parser at all) got a harness-side
text-split workaround instead. Results after fixing and re-running:

| model | Quality before → after | LocalScore before → after |
|---|---|---|
| Nemotron-3-Nano-30B-A3B | 33.3 → 63.6 | 60.9 → **80.7** |
| Nemotron-3.5-Lightning-30B-A3B | 41.7 → 63.4 | 66.6 → 77.1 |
| Muse-Glimmer-30B (custom template, `*` caveat) | 34.8 → 63.9 | 40.8 → 54.2 |

All three still cap out on `tool_use`/`multi_step`/`autonomous_planning` — no vLLM tool-call-parser
exists for either model family in this build, a separate, still-open gap. Full writeup, including
how each was found and confirmed via raw transcripts, is in
[METHODOLOGY.md](METHODOLOGY.md).

Full numbers, the "best model for X" breakdown, and the complete methodology are on the
[live leaderboard](https://abhishek085.github.io/dgx_spark_benchy/) — this section is just a
manually-updated highlight reel, not the source of truth.

## What's in the box

| Command | What it measures |
|---|---|
| `speed` | Raw inference speed: how long before the first word, how fast the words come after that, and how that changes as you feed it a longer document. Also probes the largest context it can actually handle. |
| `checks` | Quick sanity checks: does it write code that actually runs, does it call tools correctly, can it find a fact buried in a long document. |
| `eval` | A 22-task graded exam across 10 skill areas (tool use, following instructions, safety, robustness to bad input, multi-step planning, and more), each repeated multiple times so a lucky guess doesn't look like real skill. |
| `capacity` | **How many people can use it at once** — sends increasing numbers of simultaneous conversations until answers get measurably worse or slower, and reports the real ceiling, per workload shape (tool-chain agent, coding, casual chat). |
| `hermes` | A composite **Hermes Score** for running it behind a personal-agent harness specifically: does it complete real agent tasks (tools, web search, remembering things across a conversation), how many sessions can it sustain, and how fast does it start responding — all rolled into one 0-100 number. |
| `interconnect` | Bandwidth between Spark nodes over RoCE — only relevant for multi-node clusters, skips cleanly otherwise. |

*(`speed`/`checks`/`interconnect` used to be called `tier2`/`tier3`/`tier1` — those names still
work as aliases if you have scripts using them, but the commands themselves are unchanged.)*

Every run writes to one long-format CSV (`results/spark_bench_plus.csv`) plus a per-run Markdown
report, so results stay comparable over time — and `leaderboard.py` folds everything into the
one-row-per-model view above.

See **[METHODOLOGY.md](METHODOLOGY.md)** for exactly what each command sends and measures, with
real example output.

## Benchmark your own model

Works against any OpenAI-compatible `/v1/chat/completions` endpoint — vLLM, llama.cpp, SGLang,
OpenRouter, your own fine-tune, whatever you're already serving. `spark_bench_plus.py` never
starts a server for you by default (except the optional `--vllm-cmd`/`--skip-restart` path on
`capacity`, below) — point it at something already running.

### Full pass

```bash
git clone https://github.com/abhishek085/dgx_spark_benchy.git
cd dgx_spark_benchy
# stdlib only — no pip install needed, just Python 3.10+

./spark_bench_plus.py speed --label my-model \
  --model your-model --endpoint http://localhost:8000/v1 \
  --contexts 4096,32768 --concurrency 1,4,16

./spark_bench_plus.py eval --label my-model \
  --model your-model --endpoint http://localhost:8000/v1 --repeats 3

./spark_bench_plus.py capacity --label my-model \
  --model your-model --endpoint http://localhost:8000/v1 \
  --skip-restart --profiles orchestrator,coding_agent,chat_agent \
  --concurrency 1,2,4,8,16,32

./leaderboard.py --write   # -> results/LEADERBOARD.md + results/LEADERBOARD.html
./model_wiki.py --write    # -> results/MODEL_WIKI.md
```

`--skip-restart` on `capacity` assumes your server is already running; omit it and pass
`--vllm-cmd` if you want that command to manage vLLM restarts across GPU-utilization levels itself
(locally or over SSH via `--ssh-host`).

**If you're testing concurrency past a handful of requests, pass `--profiles-file`** (see
"Workload profiles" below) instead of relying on the 3 built-in tasks per profile. With only 3
tasks, `capacity`/`hermes` cycle through them as concurrency grows (`tasks[i % len(tasks)]`), so a
harder task entering the mix at, say, concurrency=2 can look identical to "broke under load" —
the ceiling ends up measuring task difficulty, not load. `generate_data.py`'s output
(`profiles/generated.json`, ~30 tasks/profile) or your own `--profiles-file` avoids that.

### Fast screening for a new candidate model

If you're trying a lot of quants (NVFP4, AWQ, unsloth releases, your own fine-tunes) and just
want a quick read before committing to a full multi-repeat eval:

```bash
./quickbench.sh <label> <model> <endpoint> [gpu_util]

# e.g.
./quickbench.sh qwen3-nvfp4-v2 unsloth/Qwen3-32B-NVFP4 http://localhost:8001/v1 0.85
```

This runs `checks` (sanity), a 1-repeat `eval` (all 10 domains), and a single-`gpu_util`
`capacity` pass against `orchestrator`/`coding_agent`/`chat_agent`, then rebuilds
`results/LEADERBOARD.md`. The candidate's own server needs to already be serving at `--endpoint`
— quickbench doesn't start vLLM for you, since serving flags vary too much across quant formats
to assume one invocation fits every candidate. If you're running another resident model on the
same box that needs its memory freed up first, stop/start that yourself around the call — that's
outside quickbench's scope on purpose, since it depends entirely on your own setup.

## Workload profiles — built for any harness, not just one

`agent_profiles.py` ships profiles covering the common shapes of agent traffic — multi-step
tool-chain planning (`orchestrator`), code generation graded by actually executing the output
(`coding_agent`), casual multi-turn chat (`chat_agent`), and the broader personal-agent shape
behind the Hermes Benchmark (`hermes`: tool chains including web search/file reads, long-context
recall inside a multi-turn session, remembering stated preferences across turns).

Don't want to touch Python? Point `--profiles-file` at a JSON file with your own harness's real
prompts instead — see `profiles/example_custom_profile.json`. Supported graders: `keyword`,
`tool_sequence`, `json_valid`, `code_exec` (executes the reply's code and checks the result
against test cases). Benchmarking against your **actual** prompts will always be more
representative than the generic profiles — copy one and edit it to match your real traffic if you
can.

`generate_data.py` can also use a large model to generate a bigger, more varied task pool than the
handful of hand-written examples each profile ships with — useful once you're pushing
concurrency high enough that repeating a few prompts would flatter prefix-caching more than real
varied traffic would. See `METHODOLOGY.md` and the script's own `--help` for details.

## Where the benchmark data comes from

Not copied from another project, and not scraped — two sources, both in this repo:

- **The 22 graded `eval` scenarios** (`eval_scenarios.py`) and each workload profile's handful of
  starter tasks (`agent_profiles.py`) are hand-written for this project. The grading *philosophy*
  (partial credit, trial statistics) follows spark-bench's lead — credited above — but the actual
  task content is original.
- **The larger generated task pool** (`profiles/generated.json`, 128 tasks across 4 profiles) was
  produced by `generate_data.py` pointed at a big model — `nvidia/NVIDIA-Nemotron-3-Super-120B-
  A12B-NVFP4` running on this same box — asked to write realistic, varied agent-task prompts
  matching each profile's shape. It's synthetic, not sourced from real user traffic, and it's
  checked into the repo so anyone cloning it gets the same larger task pool without needing to
  regenerate it (or own a model big enough to). Rerun `generate_data.py` yourself (with any model)
  if you want a different/fresh batch — see `METHODOLOGY.md`.

## Publishing your leaderboard

`results/LEADERBOARD.html` (built by `leaderboard.py --write`) and the root `index.html` (a
one-line redirect into it) are both committed — not gitignored, unlike the raw CSV/run
markdown/artifacts — specifically so GitHub Pages can serve them straight from the repo with no
build step. To turn that on for your own fork: **Settings → Pages → Source: Deploy from a
branch → Branch: `main`, folder `/ (root)` → Save.** GitHub gives you a
`https://<you>.github.io/<repo>/` URL a minute or two later; every time you re-run
`leaderboard.py --write` and push, the published page updates on the next Pages build.

## Repository structure

```
dgx_spark_benchy/
├── spark_bench_plus.py    # CLI entrypoint — speed/checks/eval/capacity/hermes/interconnect
├── eval_scenarios.py       # 22 graded scenarios across 10 domains
├── agent_profiles.py       # orchestrator/coding_agent/chat_agent/hermes workload profiles
├── generate_data.py        # generator-model -> larger diverse task pool JSON for any profile
├── leaderboard.py          # builds results/LEADERBOARD.md + .html from accumulated CSV results
├── model_wiki.py           # builds results/MODEL_WIKI.md — GB10 fit + recommendations + roadmap
├── detailed_leaderboard.py # builds results/DETAILED_LEADERBOARD.md — server config + per-concurrency p50/p95 latency detail
├── quickbench.sh           # fast checks+eval+capacity screening pass for a new model candidate
├── METHODOLOGY.md          # how every number on the leaderboard is actually measured
├── profiles/
│   └── example_custom_profile.json
├── assets/
│   └── logo.svg
└── results/                 # CSV + per-run markdown + saved visual artifacts (gitignored)
    ├── runs/
    └── artifacts/
```

## Design principles

- **stdlib only.** No dependency hell on a Spark box you're also using for training runs.
- **Partial credit, not pass/fail.** A model hitting 2 of 3 required tool calls scores 0.66, not 0.
- **Trial statistics matter.** Every eval scenario runs `--repeats` times; Pass@1 vs Pass@K exposes flakiness a single run hides.
- **Real load, not single-request numbers.** Capacity and Hermes Score both come from sending
  actual concurrent traffic, not extrapolating from one request.
- **Long-format CSV.** Every run appends comparable rows — build your own view of the data however you like.

## Roadmap / what's not measured yet

- **Context-handling and memory-management comparison.** `speed`'s context probe reports the
  *largest* context a model handled, but not *how* different architectures manage that memory —
  KV-cache quantization, prefix-cache reuse across conversation turns, Mamba/hybrid-attention
  models that scale near-linearly with context versus full-attention models that don't. That
  matters specifically for a multi-turn agentic harness like Hermes, where the same growing
  conversation gets re-processed turn after turn. Planned, not built yet.
- A golden-gate grader self-check, an endpoint preflight probe, and degenerate-score quarantine
  flags — production-hygiene gates that matter more for a public multi-model leaderboard than for
  benchmarking your own box, but a reasonable place to contribute if you want to extend this.

## Contributing

Scenarios, workload profiles, and graders are all just data — adding one is adding a dict to a
list. PRs adding realistic profiles for other popular harnesses, or closing the gaps above, are
welcome.

## License

MIT — see [LICENSE](LICENSE).

## Community & Discussion

- **GitHub Issues** — Report bugs, submit model benchmarks, request features
- **Discord** — Join the #dgx-spark thread at [Nokast DFW](https://discord.gg/nokast) for real-time discussion
- **X/Twitter** — [@abhi43210](https://x.com/abhi43210) — follow for benchmark updates and new model results

## Installation

### Clone & run (no dependencies)

```bash
git clone https://github.com/abhishek085/dgx_spark_benchy.git
cd dgx_spark_benchy
python3 spark_bench_plus.py --help
```

### pip install (coming soon)

```bash
pip install dgx-spark-benchy
```

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgments

Built as an extension of [spark-bench](https://github.com/Weschera/spark-bench) by Weschera —
the original raw-inference-speed and graded-scenario benchmark design for DGX Spark, and the
partial-credit/trial-statistics grading philosophy, originate there. This project adds the
capacity/concurrency dimension, the Hermes Benchmark, and the model wiki on top of that
foundation.
