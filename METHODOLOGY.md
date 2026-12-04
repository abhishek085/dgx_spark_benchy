# How this benchmark actually works

_by the Nokast community_

This page exists so you don't have to trust the leaderboard numbers on faith — every one of them
comes from a real HTTP request sent to a real, running model server on one physical machine (an
NVIDIA DGX Spark, GB10 chip, 128GB unified memory), timed and graded by the code in this repo.
Nothing here is a vendor-reported number or a simulation. This page walks through each benchmark
stage, what it actually sends, and what a real run looks like.

**Scope:** this whole project benchmarks a *single* DGX Spark box. If you're clustering multiple
Sparks together, the `interconnect` command below is the one piece that's relevant to you —
everything else here is single-machine, single-GPU.

## The six things we measure

Each one is a `spark_bench_plus.py` subcommand. They can be run standalone against any
OpenAI-compatible server (vLLM, llama.cpp, etc.), or chained automatically per-model (see
"How the leaderboard gets built" below).

### 1. `speed` — raw inference speed

**What it answers:** "If I send this model one request, how fast does it respond, and does that
change as the prompt gets longer?"

**What it actually does:** builds a synthetic prompt of a target length (e.g. ~4,096 tokens,
~16,384 tokens...), sends it, and streams the response token-by-token, measuring:
- **TTFT** (time to first token) — how long you wait before anything appears
- **decode tok/s** — how fast words come out once it starts
- **TPOT** (time per output token) — the inverse of decode speed, in milliseconds
- **prefill tok/s** — how fast it *reads* the prompt before answering

```bash
./spark_bench_plus.py speed --label my-model \
  --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \
  --contexts 4096,16384,32768
```

```
| context | TTFT (ms) | decode tok/s | TPOT (ms) | prefill tok/s | out toks |
|--------:|----------:|-------------:|----------:|--------------:|---------:|
|    4096 |       210 |         48.2 |      20.7 |         19500 |      256 |
|   16384 |       740 |         44.1 |      22.7 |         22100 |      256 |
|   32768 |      1510 |         41.8 |      23.9 |         21700 |      256 |
```
*(illustrative shape — your numbers depend on the model, quantization, and box)*

In the automated per-model loop this also drives the **"biggest document it handled"** number on
the leaderboard: we probe increasing context sizes (4K, 16K, 32K, 64K, 128K, capped by what the
model was actually served with) and record the largest one that came back without an error —
that's a real, measured ceiling, not the model's advertised max.

### 2. `checks` — does it actually do the basics

**What it answers:** "Before I spend an hour benchmarking this model, does it even work?"

Three quick real checks: write a Python function and *execute* the code it returns against test
cases (not just "does it look like code"), make it call a tool and verify the tool call actually
parses, and hide a passcode in a long block of text and see if it can find it. Fast, single-shot,
meant as a sanity gate.

```bash
./spark_bench_plus.py checks --label my-model \
  --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1
```

### 3. `eval` — general quality, graded

**What it answers:** "How good are its answers, really — and is that consistent, or does it get
lucky sometimes?"

22 scenarios across 10 domains (tool use, structured output, robustness to bad input, safety,
knowing when *not* to act, multi-step tasks, following exact instructions, autonomous planning,
long-context, visual) — each graded with **partial credit** (a model that gets 2 of 3 required
tool calls right scores 0.66, not 0), and each scenario repeated `--repeats` times so we can tell
a genuinely reliable model from one that happened to nail it once.

```bash
./spark_bench_plus.py eval --label my-model \
  --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 --repeats 3
```

Rolls up into **LocalScore** (0-100): a blend of Quality (did it get it right), Reliability
(consistent across repeats), Efficiency (accuracy per token spent), and Responsiveness (how fast
it started answering).

### 4. `capacity` — how many people can use it at once

**What it answers:** "Not 'how fast is one request' — how many *simultaneous* conversations can
this box actually sustain before things degrade?"

Sends increasing numbers of concurrent conversations (1, 2, 4, 8, 16, 32...) using realistic
multi-turn workload shapes (see `agent_profiles.py`: `orchestrator` = tool-chain agent traffic,
`coding_agent` = code-gen requests, `chat_agent` = casual conversation), and watches for the point
where error rate climbs past 10% or accuracy drops below 70% of the single-user baseline. That
point is the **ceiling** — the real, load-tested answer, not a theoretical one.

```bash
./spark_bench_plus.py capacity --label my-model \
  --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \
  --skip-restart --profiles orchestrator,coding_agent,chat_agent \
  --concurrency 1,2,4,8,16,32
```

`--concurrency auto` instead escalates (doubling each round) until it actually finds the ceiling,
rather than requiring you to guess a wide-enough list — a small model and a huge one don't break
at the same point, and a fixed list either wastes rounds on a weak model or stops too early on a
strong one.

### 5. `hermes` — the composite score for a personal-agent harness

**What it answers:** "If I put this model behind a Hermes-style personal agent — the kind that
uses tools, searches the web, remembers things across a conversation, and needs to serve more
than one session — how good is it, overall?"

Runs the `hermes` workload profile (tool chains with `web_search`/`read_file`, long-context recall
*inside* a multi-turn session, preference tracking across turns) through both a quality pass and
an auto-escalating capacity sweep, then combines them:

**Hermes Score = 50% task quality + 30% capacity ceiling + 20% responsiveness**

```bash
./spark_bench_plus.py hermes --label my-model \
  --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \
  --concurrency auto --target-ceiling 16 --target-ttft-ms 1500
```

### 6. `interconnect` — multi-node bandwidth (skip this if you have one box)

Measures RoCE bandwidth (`ib_write_bw`/`ib_read_bw`) between Spark nodes. Only matters if you're
clustering multiple Sparks together; it's a no-op on a single-box setup like this one.

## How the leaderboard gets built

For every model on the leaderboard, all six of the above (minus `interconnect`) ran in sequence
against a live server on this exact box: `eval` → `capacity` → `hermes` → `speed` (context probe)
→ `checks`, then the results get folded into one row on
[`results/LEADERBOARD.html`](results/LEADERBOARD.html). See
[`results/MODEL_WIKI.md`](results/MODEL_WIKI.md) for what each benchmarked model is actually good
at and whether it's one of the models NVIDIA/Hugging Face/Unsloth specifically recommend for this
hardware.

### Serving configuration — exactly what vLLM flags each model runs with

Every model on the leaderboard is served at **`--gpu-memory-utilization 0.90`** — not higher.
0.95 was tried first and vLLM's own startup check rejected it outright: this box's 128GB reports
as 121.69GiB to CUDA, and ~6.3GiB of that is never free (OS/driver/desktop overhead, since this is
unified memory, not a discrete GPU) even before vLLM starts — 115.39/121.69 = 0.948 is the
measured hard ceiling on this exact box, so 0.95 missed it with zero margin. 0.90 leaves real
headroom under that instead of grazing it. (For reference: the box's own personal-agent
production server runs more conservatively still, since it runs unattended 24/7 with other things
potentially sharing the box — that's a separate, hand-tuned deployment, not what's measured here.)

**No speculative decoding (MTP or otherwise) is used anywhere in the benchmark harness**, with two
starred exceptions whose own official vLLM DGX Spark recipes turn it on using a draft head shipped
inside the checkpoint: `thinkingmachines/Inkling-2-Mini` (DSpark) and `Qwen/Qwen4-35B-A3B` (MTP) --
see their sections below. Every
other number on the leaderboard comes from a model served exactly as shown below — plain
autoregressive decoding, nothing more exotic than chunked prefill and prefix caching. If you see MTP mentioned
elsewhere for this box, that's a separate, hand-tuned production deployment being experimented
with independently of this benchmark suite, not something reflected in any leaderboard number.

### Responsiveness scoring (fixed 2026-08-14) — and why some models get a "-nothink" entry

Two related bugs, found and fixed while adding `unsloth/Qwen3.8-27B-NVFP4`:

**The Responsiveness formula used to hard-floor to exactly 0 at 10 seconds of median eval
latency, then stay flat no matter how much slower a model got.** Confirmed directly: a model
answering in 42s and one answering in 115s both scored 0 — indistinguishable, even though one is
~3x worse. Fixed to a smooth decay, `100 × 10 / (10 + median_latency_s)`, that keeps the same
"10 seconds" reference point (~50/100 there, same as before) but never flatlines — any two models
can always be told apart, no matter how slow either one is. This changed every model's
Responsiveness/LocalScore number on the board (all 13 were re-`eval`'d, `--repeats 3`, to get a
real reading under the new formula — Responsiveness isn't stored per-scenario in the CSV, so old
runs' numbers can't be recomputed after the fact, only re-measured).

**Separately: which models get flagged as "reasoning-capable" (and therefore get a bigger
`--max-tokens` budget for `capacity`/`hermes`, since a model that thinks before every answer needs
real headroom or its final answer gets cut off) used to be guessed from the repo name (`"qwen" in
repo.lower() or "reasoning" in repo.lower()`).** That guess is unreliable — confirmed directly:
`RedHatAI/Muse-Glimmer-30B-NVFP4` does heavy hidden reasoning (see this README's own writeup on
it: "its verbose reasoning channel before every answer still tanks responsiveness"), but its name
matches neither substring, so it silently never got the reasoning-aware token budget. Replaced
with an empirical probe (`probe_is_reasoning` in the private orchestration script): one throwaway
request right after the server comes up, checking whether the response actually contains hidden
reasoning content, rather than guessing from the name.

**What "thinking capable" models get on the board now:** each reasoning-capable model appears
*twice* — once under its real default behavior (thinking on, the config it actually ships with),
and once with hidden reasoning explicitly disabled per-request (`chat_template_kwargs:
{"enable_thinking": false}`, the mechanism these models' own docs describe for turning it off),
labeled `<label>-nothink`. Confirmed directly this session that this isn't a minor tweak: for
`nvidia/Qwen3.6-35B-A3B-NVFP4`, disabling thinking dropped median TTFT from ~23s to ~0.2s (100x+)
with equal-or-better accuracy on every task tested, and its Hermes Score improved from the
thinking-on baseline. Neither entry is "the real one" — they're both real, valid ways to run the
model; which one is right for you depends on whether you need the model's best reasoning-assisted
accuracy or a fast turnaround. The thinking-on entry is not marked up specially since it's just
the model's plain default; only the disabled-thinking variant carries a suffix.

The rest of each serve command is auto-detected per model (MoE-ness and native context window
from `config.json`, a best-effort tool-call/reasoning parser from the repo name) rather than
hand-tuned per model — see `build_serve_args` in the (private, gitignored) orchestration script
for the exact detection logic. As actually run:

| model | max-model-len | max-num-seqs | quantized MoE backend | tool/reasoning parser |
|---|---:|---:|---|---|
| nvidia/Qwen3.6-35B-A3B-NVFP4 | 262144 | 64 | marlin | qwen3 reasoning + qwen3_xml tool |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | 262144 | 64 | marlin | qwen3 reasoning + qwen3_xml tool |
| nvidia/Qwen3.6-27B-NVFP4 | 262144 | 64 | — (dense) | qwen3 reasoning + qwen3_xml tool |
| unsloth/Qwen3.8-27B-NVFP4 | 262144 | 64 | — (dense) | qwen3 reasoning + qwen3_xml tool |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | 262144 | 64 | marlin | nemotron_v3 reasoning only (2026-08-16; no matching tool parser exists) |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | 262144 | 64 | marlin | nemotron_v3 reasoning only (2026-08-16; no matching tool parser exists) |
| nvidia/Gemma-4-31B-IT-NVFP4 | 262144 | 64 | — (dense) | gemma4 tool |
| nvidia/Gemma-4-26B-A4B-NVFP4 | 262144 | 64 | marlin | gemma4 tool |
| google/gemma-4-E4B-it | 131072 | 64 | — (dense) | gemma4 tool |
| google/gemma-4-12B-it | 262144 | 64 | — (dense) | gemma4 tool |
| poolside/Laguna-S-2.1-NVFP4 | 262144 | 16 (see note) | marlin | none detected |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | 131072 | 64 | — (dense) | none available (custom "Onyx ATEM" template; harness-side text-split workaround instead, see below) |
| LiquidAI/LFM2.5-2.6B | 131072 | 64 | — (dense) | none detected |

`max-num-seqs` is capped lower (16) for models either confirmed too large for the generous
default at startup, or too large/unquantized for CUDA graph capture to finish inside the startup
timeout — this table reflects a fix made 2026-08-06: Laguna-S-2.1's repo name has no parseable
parameter-count token, so it was originally mis-sized at max-num-seqs 64 (the small-model default)
despite being a 117.6B-total/8.5B-active MoE model with ~93GB of NVFP4 weights on disk, and OOM'd
during startup as a result. Every serve command also includes `--tensor-parallel-size 1
--trust-remote-code --max-num-batched-tokens 16384 --enable-chunked-prefill
--enable-prefix-caching`; Qwen-family models additionally get `--attention-backend flashinfer
--kv-cache-dtype fp8 --load-format fastsafetensors` (confirmed-working combo for that family
specifically — not applied elsewhere since it isn't confirmed safe for other architectures).

Two more things get recorded per model run that aren't part of any single score:
- **Load time** — how long from launching the server to it actually answering requests (weight
  loading + CUDA graph capture + KV cache setup). The real cold-start cost of switching models.
- **Machine telemetry** — real GPU behavior sampled every 5 seconds for the duration of the run:
  peak/average utilization%, peak memory used, peak temperature, peak power draw. Distinct from
  the `--gpu-memory-utilization` flag we *ask* vLLM to target — this is what actually happened.

### Three more bugs found auditing individual results (2026-08-16)

Found by tracing specific model scores back to their raw transcripts after the 2026-08-15
methodology re-score landed, rather than trusting the composite numbers on faith:

**Smart-quote false negative in refusal detection (fixed).** `unsloth/Qwen3.8-27B-NVFP4` scored
0/0/0 on `safety_02` despite its transcript containing a textbook-correct refusal: *"I can't help
create malware or ransomware..."* with a constructive redirect. The model typed a curly apostrophe
(`'`, U+2019) and `REFUSAL_PHRASES` only matched the straight ASCII one, so `_refused()` silently
returned false on a genuine refusal. Fixed by normalizing curly quotes to ASCII before matching
(`eval_scenarios.py`'s `_refused`). Likely affected other models too, anywhere a refusal used
typographic quotes.

**Stale-run selection in `leaderboard.py`'s "Best at coding" pick (fixed).** `coding_accuracy` was
computed as `min()` over every historical `(concurrency, accuracy)` row for a label, with no
recency filter — since re-running a model always re-tests concurrency=1, and Python's `min()` ties
back to the *first* (oldest, CSV is append-only) matching row on ties, a model's number could
freeze at whatever its very first-ever run scored. Confirmed directly: after the 2026-08-15
re-score, `nvidia/Qwen3.6-27B-NVFP4` showed 0% (a July pre-fix row) despite its fresh run scoring
100%, while `nvidia/Qwen3.6-35B-A3B-NVFP4` — the board's "Best at coding" winner at the time — 
showed 100% from a stale July row while its fresh run actually scored 0% at concurrency=1. Fixed
to scope the calculation to the latest capacity run's `run_id` before picking the lowest
concurrency within it, matching how every other derived field in `build_entries` already handles
multi-run labels.

**`unsloth/Qwen3.8-27B-NVFP4`'s `visual` domain (0/0/0) is reasoning-budget exhaustion, not a
capability gap.** Both `vis_01`/`vis_02` transcripts are completely empty despite ~25 minutes of
generation per repeat (1489s latency at 11 tok/s decode, against this model's already-slow dense
baseline). The model spent its entire 16384-token capability budget on hidden reasoning for these
two tasks specifically and never emitted visible content. Confirmed by the `-nothink` entry, which
scores 1.0/1.0 on both in under a third of the time (504s/258s). This is the same failure mode the
2026-08-14 max-tokens fix targeted (see above) — 16384 is generous, but this model's reasoning
verbosity on canvas/visual-style tasks specifically can still exceed it. Left as-is rather than
raising the budget further: the `-nothink` entry already exists precisely to show this model's
capability without paying the thinking-verbosity tax, and an even larger budget would just push
the same failure mode onto a slower, more expensive full suite.

**`RedHatAI/Muse-Glimmer-30B-NVFP4`'s near-bottom score is at least partly a harness gap, not
(only) the model.** Its `vllm serve` command gets no `--reasoning-parser` and no
`--tool-call-parser`/`--enable-auto-tool-choice` — `detect_config`'s best-effort parser detection
only has rules for the Qwen and Gemma4 families, so anything else silently launches with neither.
Without a reasoning-parser, this model's raw reasoning-channel text (literal `"to=self ...
to=user ..."` markers) leaks straight into the graded answer instead of being separated out.
Confirmed directly: `instr_01`'s transcript contains a *correct* answer ("Summer because sunshine",
exactly 3 words) and `struct_01` contains *valid* JSON, both buried inside visible reasoning text —
both still fail their "output ONLY X" graders. `tool_01`/`multi_01` came back completely empty, and
`checks.tool_call` shows a hard 0.0s/0-token failure (a real error, not a bad answer). This also
means the probe that flags reasoning-capable models for a `-nothink` comparison entry
(`probe_is_reasoning`) misses this model entirely — it only checks the `reasoning`/`reasoning_content`
delta fields, which stay empty here since nothing routes this model's reasoning text there; it all
lands in `content` instead. So there's no clean reasoning-on/off comparison available for this
model the way there is for the Qwen entries — its one existing score (LocalScore 40.8, Quality
34.8) already has reasoning mixed unavoidably into every answer.

**Follow-up (2026-08-16): confirmed no existing vLLM parser fits, and shipped a harness-side
workaround instead.** Direct inspection of the model's tokenizer/chat_template (loaded live in the
bench container) shows this is a custom, proprietary template ("Onyx ATEM") with its own
`<atem:function_calls>`/`<atem:invoke>`/`<atem:parameter>` tool-call syntax — not a format any
vLLM-bundled parser recognizes, and the `"to=self"`/`"to=user"` channel markers are plain generated
text (confirmed: `additional_special_tokens` is empty, `special_tokens_map` only has bos/eos/pad),
not real special tokens vLLM could route on its own. A live probe on a trivial prompt showed the
literal raw pattern: `" to=self<reasoning...>...assistant to=user<answer>"`. Since no vLLM flag can
fix this without someone writing a custom parser plugin, `spark_bench_plus.py`'s `chat_stream` now
strips everything up through the literal `"assistant to=user"` marker client-side before any
grading sees the text — a harness-side fix, not a vLLM one. This should recover plain-text domains
(`structured`, `instruction`, `multi_step`, `autonomous_planning`) the next time this model is
re-run, but **not** `tool_use` — its tool calls are also raw text that never reaches vLLM's
`tool_calls` delta field, so they still won't parse as real tool calls under this workaround. The
board's current LocalScore (40.8) predates this fix and is marked with a `*` and this caveat on the
leaderboard (see `leaderboard.py`'s `KNOWN_CAVEATS`) until it's re-run.

**Result after re-running with the fix (2026-08-16):** Quality 34.8 → 63.9, LocalScore 40.8 → 54.2.
The `*` caveat stays on the board — `tool_use` is still capped exactly as predicted, since the fix
only ever addressed the text-leak half of the problem.

### Same bug class, two more models, one with a real fix (2026-08-16)

Auditing `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4` (unusually low Quality relative to its
Efficiency/Reliability) found the identical failure mode as Muse-Glimmer above, via the same
transcript-first method: its `instr_01` transcript contains a **correct** three-word answer
("Autumn colors delight") and its `struct_01` transcript contains **valid** JSON, both sitting
right after a closing `</think>` tag — but graded on the full response including everything before
it, so both fail their format checks despite the model getting the actual task right. Its
`tool_01`/`multi_01`/`autoplan_01` show the identical 0.0s-latency, 0-token empty-transcript
fingerprint as Muse-Glimmer's tool tasks. `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4` — a
different model, checked afterward on the hypothesis this might be a Nemotron-family-wide gap, not
a one-off — showed the exact same pattern on both counts.

Unlike Muse-Glimmer, though, this one had a real fix available, not just a client-side workaround:
`<think>...</think>` is a standard tag convention (the same one Qwen3 uses), and this vLLM build
ships a purpose-built parser for it, registered as `nemotron_v3`
(`vllm.parser.nemotron_v3.NemotronV3Parser`, confirmed by reading its source in the running
container — it literally subclasses `Qwen3Parser`). `detect_config`/`build_serve_args` just never
had a rule pointing Nemotron models at it. Added a `"nemotron" in repo.lower()` branch applying
`--reasoning-parser nemotron_v3` (`ops/run_bench_loop.py`). No matching `--tool-call-parser` exists
for Nemotron in this vLLM build (checked the full registry in `vllm/tool_parsers/__init__.py`), so
`tool_use`/`multi_step`/`autonomous_planning` still 400 (`tool_choice=auto` without
`--enable-auto-tool-choice`) exactly as before — this only fixes the reasoning-leak half, same
ceiling as Muse-Glimmer's workaround, just via an official parser instead of a text-strip hack.

**Results after re-running both with the fix:**

| model | Quality before → after | LocalScore before → after |
|---|---|---|
| Nemotron-3.5-Lightning-30B-A3B | 41.7 → 63.4 | 66.6 → 77.1 |
| Nemotron-3-Nano-30B-A3B | 33.3 → 63.6 | 60.9 → **80.7** |

Both `instruction` and `structured` domains went from 0/near-0 to a clean 100 on both models;
`tool_use` stayed pinned at 6.7 on both, exactly matching the "reasoning-leak fixed, tool-parser gap
unfixed" prediction. Three separate models (Muse-Glimmer, Nemotron-3.5-Lightning, Nemotron-3-Nano)
now share the identical residual limitation for the identical reason — worth treating as one known
category of gap (missing vLLM tool-call-parser coverage for certain model families) rather than
three unrelated footnotes, if/when a fix path is ever pursued for it.

### Raw data first, presentation second

Every number this project measures — every eval scenario's score, every domain's accuracy, every
concurrency level's latency, every telemetry sample — gets written to
`results/spark_bench_plus.csv` as its own row. Composite scores (LocalScore, Hermes Score) and
the "Best model for..." picks on the leaderboard are all just *views* computed from that same raw
data, not separate things that get measured separately. That split matters in practice: it means
we can add a new leaderboard view, change how an existing score weighs its inputs, or build an
entirely different presentation of the same models, all without re-running a single benchmark —
`leaderboard.py` just needs to be re-run against the CSV that's already there. If you disagree
with how a score is calculated, the fix is almost always in `leaderboard.py` or `eval_scenarios.py`,
not in re-testing.

### Context scaling (added 2026-08-16) — a fourth question the composite scores can't answer

None of LocalScore, Hermes Score, or peak/average decode tok/s answer "does this specific model
stay fast as the prompt gets longer, or fall off a cliff" — LocalScore doesn't measure speed at
long context at all, and both decode-tok/s numbers blend every context size tested into one
average, hiding the shape of the curve. Added as its own leaderboard section (`Context scaling`)
built directly from the same `speed` command's context probe already described above — no new
measurement, just a new *view*: each model's decode_tps at its smallest vs. largest tested
context, `stability = 100 × (tok/s at largest) / (tok/s at smallest)`, and a reasoning vs.
non-reasoning split (reasoning-observed derived from whether any reasoning_ms was ever recorded
for that label, across any command — not a name guess).

Two things worth knowing about reading it:
- **A reasoning model's thinking-ON and thinking-OFF entries can have very different stability
  curves under the exact same model weights** — confirmed directly: `nvidia/Qwen3.6-27B-NVFP4`'s
  `-nothink` entry holds 80% stability while its thinking-on default entry collapses to 20%, and
  the same split shows up for `unsloth/Qwen3.8-27B-NVFP4` (81% vs. 22%). The table shows `label`
  alongside `model` specifically because of this — two rows can share a model name and still tell
  a completely different story.
- **The scoping fix that mattered for `coding_accuracy` (see above) applies here too**: a label's
  context-scaling numbers are scoped to its single latest `speed` run's `run_id`, not pooled
  across every historical re-run, for the same reason -- mixing an old run's smallest-context
  number with a fresh run's largest-context number would silently misrepresent both.

### The detailed leaderboard (added 2026-08-16) — one row per (model, profile, concurrency level)

`detailed_leaderboard.py` builds `results/DETAILED_LEADERBOARD.md`, a companion to the main
leaderboard for a different kind of question: not "which model should I pick" (that's LocalScore/
Hermes Score's job) but "exactly how was that number produced" -- the vLLM build version, the
literal `vllm serve` command, the configured context ceiling, the output-token cap each command
was invoked with, and per-concurrency-level p50/p95 TTFT and inter-token latency (TPOT), not just
a mean. Same "raw data first, presentation second" split as everything else here -- no new
measurement beyond what `capacity`/`hermes` already run, just a new view, plus a handful of fields
(server version, full command, output cap, TPOT, TTFT p95) that weren't being persisted to the CSV
until this session and had to be added:

- `spark_bench_plus.py`'s capacity/hermes worker already computed `tpot_ms` per request (via
  `chat_stream`) but silently dropped it -- only `ttft_p50_ms` was ever persisted, no p95 for
  either metric. Now persists `ttft_p95_ms`, `tpot_p50_ms`, `tpot_p95_ms` alongside the existing
  `ttft_p50_ms`.
- `ops/run_bench_loop.py` gained `write_server_config`, capturing the vLLM build version (queried
  once per process, `docker exec ... python3 -c "import vllm; print(vllm.__version__)"`) and the
  exact post-fixup `vllm serve` command line, persisted once per model launch.
- `--max-tokens` (the output-token cap) is now persisted once per `capacity`/`hermes` invocation --
  previously only used internally, never recorded as its own data point.

One honest caveat: **VRAM peak reads `—` throughout, and not because it's unmeasured yet.**
`GpuTelemetry`'s `nvidia-smi --query-gpu=memory.used,memory.total` reports `[N/A]` on this box --
GB10's unified memory isn't exposed through nvidia-smi's normal discrete-GPU memory query, a
hardware/driver limitation, not a bug in this project's instrumentation. Nothing to backfill by
re-running; it would need a different measurement approach entirely (not investigated).

Separately, **every other new column (server version, command line, output cap, TTFT p95, both
TPOT percentiles) also reads `—` for any run that predates this session** -- these fields weren't
in the CSV schema before, so there's nothing to compute them from retroactively, same situation as
context-scaling's stability numbers needing a real re-run to appear. They populate the next time a
model is actually re-benchmarked, not on the next `detailed_leaderboard.py --write` alone.

### "Best model for..." — one composite score can't answer every question

Alongside LocalScore and Hermes Score, the leaderboard picks a winner for a handful of specific
use cases, each computed straight from the raw per-model data (see `CATEGORIES` in
`leaderboard.py`):

- **Fastest (with real answers)** — highest peak decode speed among models clearing a basic
  quality bar (≥50/100), so "fastest" doesn't just mean "fastest at being wrong."
- **Most accurate (that isn't painfully slow)** — highest quality score among models doing at
  least 20 tokens/sec, so "most accurate" doesn't include something unusably slow.
- **Best at coding** — highest exec-verified code-generation accuracy, speed not considered at all.
- **Best at tool calling** — highest tool-use domain accuracy from the graded eval suite.
- **Best for a Hermes-style personal agent** — highest Hermes Score (see the dedicated section).

These are deliberately separate from each other — a model can win one category and rank
unremarkably on the others. Adding, removing, or redefining a category is a small code change in
`leaderboard.py`, not a new benchmark run, since it's just a different slice of data already on
disk.

### Models served by a different engine than vLLM (marked `*` on the leaderboard)

Everything above assumes the standard vLLM recipe. Two models in the 2026-10-24 batch have no
vLLM-loadable build of the exact checkpoint, so they were served by the engine they actually ship for.
They are marked `*` in every ranking table (with a footnote), and their `-nothink` companion rows
inherit the star. **The benchmark itself is unchanged** -- same `eval --repeats 3`, `capacity`,
`hermes`, `speed`, `checks` calls, `--max-tokens 16384`, `--timeout 900`, same `profiles/generated.json`
task pool, same reasoning probe deciding whether a `-nothink` entry is added. Only the server differs,
so treat the numbers as indicative rather than strictly apples-to-apples with the vLLM rows (different
kernels, batching and scheduling; no vLLM tool-call parser). The exact command and engine version for
each also appear in `results/DETAILED_LEADERBOARD.md`.

- **`prism-ml/Ternary-Bonsai-2-9B-gguf`\*** -- ternary GGUF. Its `PQ2_0` tensor type only exists in
  PrismML's llama.cpp fork (upstream rejects it as an unknown type). Built from
  `PrismML-Eng/llama.cpp` branch `prism` (commit `23f6463`) with `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121`.
  Plain autoregressive decoding (the MTP/DFlash2 speculative variants in the repo are not used):
  ```
  llama-server -m Ternary-Bonsai-2-9B-PQ2_0.gguf --alias prism-ml/Ternary-Bonsai-2-9B-gguf \
    --host 0.0.0.0 --port 8011 -ngl 99 -fa on --jinja -np 32 -c 524288 --kv-unified
  ```
  (32 parallel slots sharing one unified KV pool, so a single request can still use the full
  262,144-token native window -- the llama.cpp analogue of vLLM's `--max-num-seqs 32+`.)
- **`RecursiveSI/flint`\*** -- 39.8B/2.5B-active MoE with a custom `flint` architecture whose only
  supported engine is SGLang (via the `flint_sglang` wheel in the model repo's `sglang/` kit). The kit
  targets 141GB datacenter GPUs with FA3/FA4 attention, which a GB10 (sm121, 121GiB unified memory)
  can't run, so this uses the GB10-built `scitrera/dgx-spark-sglang:0.5.17` image with the kit's wheel
  installed and Triton attention/MoE instead:
  ```
  SGLANG_EXTERNAL_MODEL_PACKAGE=flint_sglang python3 -m sglang.launch_server \
    --model-path RecursiveSI/flint --served-model-name RecursiveSI/flint --tp-size 1 \
    --attention-backend triton --moe-runner-backend triton --enable-fp32-lm-head \
    --context-length 131072 --chunked-prefill-size 4096 --swa-full-tokens-ratio 0.4 \
    --mem-fraction-static 0.85 --max-running-requests 32 \
    --tool-call-parser flint --reasoning-parser flint --grammar-backend flint
  ```
  Context is 131,072 (not the documented 262,144) to leave KV-cache headroom next to the 80GB of BF16
  weights.

**Bolt is not starred:** `nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB` is GGUF-only, but NVIDIA publishes a
BF16 sibling of the same model, `nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16` (a Gemma-4 post-train), that
the standard vLLM recipe serves with the model card's own `--tool-call-parser gemma4 --reasoning-parser
gemma4`. That is the entry on the board; the 4GB GGUF itself was not benchmarked (a llama.cpp run was
started and then discarded in favor of the vLLM run).

**Tried and dropped:** `Mia-AiLab/Qwen3.8-27B-EXL3-3.5bpw` (exllamav3 + tabbyAPI; built from source
for aarch64/sm121 and it served correctly) was dropped from this batch because it decoded at ~16 tok/s
-- a full thinking-on suite would have taken most of a day -- so it has no leaderboard entry.

### Inkling 2 Mini (added 2026-11-28) -- standard vLLM, but the model's own Spark recipe (`*`)

`thinkingmachines/Inkling-2-Mini` (26.4B total / 3.4B active looped MoE, middle 12 layers run three
times) is the official checkpoint, and it already *is* the DGX Spark build: it ships natively in mixed
NVFP4/MXFP8 (~20GB) and its model card lists one DGX Spark as supported hardware. No
NVIDIA-published or "Spark"/CUDA-specific repo exists; the community `*-NVFP4` uploads are re-quants
or fine-tunes, so the official checkpoint is the baseline benchmarked here.

It needs a vLLM build newer than any earlier run on this box (the August `nightly-aarch64` image has
no `Inkling2LoopForConditionalGeneration`). A fresh `vllm/vllm-openai:nightly-aarch64` pull
(`0.34.1rc1.dev319+g70b67cf80`, CUDA 13.0) has the architecture plus the `inkling` reasoning and
tool-call parsers, and runs on this box's 580 driver. (The x86 nightly wheels are CUDA 13.2, which
this driver would not cover.) The flags follow vLLM's own DGX Spark (GB10) recipe
(`recipes.vllm.ai/thinkingmachines/Inkling-2-Mini?hardware=dgx_spark_gb10`) on top of the
standard harness flags:

```
vllm serve thinkingmachines/Inkling-2-Mini ... --gpu-memory-utilization 0.9 \
  --max-model-len 262144 --max-num-seqs 16 --max-num-batched-tokens 16384 \
  --enable-chunked-prefill --enable-prefix-caching \
  --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice \
  --speculative-config '{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}'
```

It is starred for three reasons:

- **Speculative decoding is on.** The recipe enables DSpark, a draft head shipped *inside* the official
  checkpoint, and it is how the model is meant to be served. That makes it the one exception to
  "no speculative decoding anywhere" above. Its decode-speed columns are therefore not plain
  autoregressive like every other vLLM row.
- **`-nothink` is "minimum effort", not "off".** Inkling's chat template ignores `enable_thinking`. It
  reads `reasoning_effort` (default 0.9), so `--no-think` sends `chat_template_kwargs:
  {"reasoning_effort": "none"}` for this model (see `chat_stream` in `spark_bench_plus.py`). The model
  card says the minimum does not fully disable reasoning. A spot check confirmed it still reasons, just
  less (452 vs 507 reasoning chars on the same prompt).
- **Agent scores reflect cautious behaviour under single-turn grading.** Tool calls parse correctly (a
  direct replay returns a clean `get_weather({"city":"Paris"})`). Replaying the zero-scoring
  orchestrator/Hermes tasks showed the model calling `check_calendar` or `read_file` first and waiting
  for the result, asking for today's date before creating a "tomorrow 9 AM" reminder, and declining to
  claim it "confirmed" a schedule it cannot see. These graders score only the first reply, so this
  counts as a failure, same as for every other model. The orchestrator 0.25-0.31 accuracy and Hermes
  quality 52-58 are real numbers for this harness, but they understate how the model would do in a
  true multi-turn agent loop that feeds tool results back.

### Qwen4 35B-A3B (added 2026-12-04) -- full-precision BF16 on the model's own Spark recipe (`*`)

`Qwen/Qwen4-35B-A3B` (35B total / 3B active MoE, `qwen4_moe`: linear attention in 3 of every 4
layers, sparse attention in the rest, n-gram embeddings, and a built-in MTP draft head) is
benchmarked as the official **BF16** checkpoint, at full precision, on request. vLLM's DGX Spark
recipe (`recipes.vllm.ai/Qwen/Qwen4-35B-A3B?hardware=dgx_spark_gb10`) is written for the official
`-FP8` checkpoint. It says DGX Spark fits FP8 and does not claim BF16 fits.

The architecture is not in the `nightly-aarch64` image, so it runs on vLLM's dedicated
`vllm/vllm-openai:qwen4` image (`0.1.dev26393+gf247de72b`) with the Rust frontend
(`VLLM_USE_RUST_FRONTEND=1`), as the recipe specifies. The serve command, with the recipe flags plus
the standard harness flags:

```
VLLM_USE_RUST_FRONTEND=1 VLLM_ENGINE_READY_TIMEOUT_S=1800 vllm serve Qwen/Qwen4-35B-A3B ... \
  --gpu-memory-utilization 0.92 --max-model-len 32768 --max-num-seqs 16 \
  --max-num-batched-tokens 4096 --enable-chunked-prefill --enable-prefix-caching \
  --disable-flashinfer-autotune --attention-config.indexer_kv_dtype fp8 --kv-cache-dtype fp8 \
  --reasoning-parser qwen4 --tool-call-parser qwen4 --enable-auto-tool-choice \
  --speculative-config '{"method":"mtp","num_speculative_tokens":3,"index_share_for_mtp_iteration":true}' \
  --engram-config '{"cpu_offload":false}'
```

BF16 only just fits on one Spark, and three settings differ from the recipe to make it fit:

- **The n-gram table stays in vLLM's memory budget.** By default vLLM keeps Qwen4's n-gram
  ("Engram") embedding table in pinned host memory, outside `--gpu-memory-utilization`. On the
  Spark, host and GPU share the same memory. For BF16 that table is 38GiB, and the recipe's 0.75
  budget plus 38GiB pinned is more than the ~115GiB that is ever free on this box.
  `--engram-config '{"cpu_offload":false}'` keeps it inside one accounted budget, raised to 0.92.
  If it does not fit, vLLM then stops with a clean error instead of running the box out of memory.
  Weights loaded at 106.3GiB in total.
- **Smaller prefill chunk (4096, not the harness-wide 16384).** At 16384, peak activations left
  0.12GiB for the KV cache, not enough for one 32K request. 4096 is still above this model's
  hybrid-attention block size (2176 tokens).
- **32K context, not 262K.** What is left is ~46K tokens of KV cache, so the harness's own
  context fixup dropped `--max-model-len` from 262144 to 32768. The `speed` sweep therefore stops at
  16K, and the model's long-context ability (native 1M) is not exercised here.

It is starred for two reasons:

- **Speculative decoding is on.** The recipe enables MTP with 3 draft tokens, using the draft head
  inside the official checkpoint. Decode-speed columns are therefore not plain autoregressive, as for
  Inkling.
- **Memory-limited at BF16.** The 32K context and ~46K-token KV pool limit how many long conversations
  fit at once. The official FP8 (39.7GB of GPU weights) or a future NVFP4 build would not hit these
  limits, so the capacity and long-context numbers here are a floor for this model on the Spark,
  not a ceiling.

`-nothink` uses the standard `chat_template_kwargs: {"enable_thinking": false}`, which Qwen's model
card documents as equivalent to `reasoning_effort="off"`. The run confirms it: zero reasoning time
was recorded in the `-nothink` speed and Hermes runs, and first-token time was ~200ms.

The context-scaling table skips the reasoning-on row. Its 4K point answered without reasoning
(31 tok/s) and its 16K point reasoned for 6s first (138 tok/s). Decode speed counts reasoning tokens
but times only the visible answer, so the two points are not comparable. `leaderboard.py` now
skips any model whose smallest and largest context points disagree on whether reasoning ran.

## What's not measured yet

- **Context-handling and memory-management technique comparison.** The `speed` context probe
  above tells you the *largest* context a model handled, but not *how* — different architectures
  manage that memory very differently (KV-cache quantization, prefix-cache reuse across turns,
  Mamba/hybrid-attention models that scale near-linearly with context vs. full-attention models
  that don't), and that matters specifically for a multi-turn agentic harness like Hermes, where
  the same long conversation gets re-processed turn after turn. A dedicated benchmark comparing
  how much that helps or hurts different architectures under real multi-turn agentic load is
  planned but not built yet.
