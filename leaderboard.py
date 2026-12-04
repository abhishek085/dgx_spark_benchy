#!/usr/bin/env python3
"""
leaderboard.py — build a leaderboard from results/spark_bench_plus.csv.

Every spark_bench_plus.py run appends long-format rows to one CSV, tagged with --label. This
groups all rows sharing a label (across separate tier2/tier3/eval/capacity/hermes invocations of
the same candidate) into one leaderboard entry, with an emphasis on numbers a non-expert can act
on directly: how big a document can this model actually handle, how fast is it, how many people
can use it at the same time, does tool-calling actually work -- not just an abstract score.

Renders:
  overall        general-purpose quality ranking (LocalScore + components)
  orchestrator   capacity ceiling on tool-chain-shaped traffic + tool-call correctness
  hermes         the composite Hermes Score view for personal-agent-harness use
  html           one row per model, every number in one flat table, plain-language headers

Usage:
  ./leaderboard.py                 # print markdown to stdout
  ./leaderboard.py --write         # also write results/LEADERBOARD.md and results/LEADERBOARD.html
  ./leaderboard.py --csv other.csv --out other.md --html other.html --write
"""

import argparse, csv, html, os, re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, "results", "spark_bench_plus.csv")
DEFAULT_OUT = os.path.join(HERE, "results", "LEADERBOARD.md")
DEFAULT_HTML_OUT = os.path.join(HERE, "results", "LEADERBOARD.html")
LOGO_PATH = os.path.join(HERE, "assets", "logo.svg")

# Labels with a known measurement caveat, marked with a "*" wherever the model name appears in a
# ranking table -- not a general mechanism, just this one confirmed case (2026-08-16) rather than
# a speculative framework for hypothetical future ones.
KNOWN_CAVEATS = {
    "muse-glimmer-30b-nvfp4":
        "No vLLM-compatible tool-call/reasoning parser exists for this model's custom \"Onyx "
        "ATEM\" chat template -- confirmed 2026-08-16, no matching vLLM plugin available. A "
        "harness-side workaround (spark_bench_plus.py's chat_stream) strips its raw reasoning "
        "text before grading, which should help plain-text domains, but its tool calls are also "
        "raw text that never reaches vLLM's tool_calls field, so tool-use-dependent numbers "
        "specifically may still understate this model's real capability. See METHODOLOGY.md.",
}

_ALT_RECIPE_NOTE = (
    "Not served through the standard vLLM recipe every other entry uses, because no vLLM-loadable "
    "build of this exact checkpoint exists -- so its numbers come from a different inference engine "
    "(%s) and are not strictly apples-to-apples with the vLLM rows (different kernels, batching and "
    "scheduling, and no vLLM tool-call parser; the eval/capacity/hermes/speed/checks suite and its "
    "settings are otherwise identical). Exact command in the Detailed leaderboard and METHODOLOGY.md.")
KNOWN_CAVEATS.update({
    "prism-ml-ternary-bonsai-2-9b-gguf": _ALT_RECIPE_NOTE % "llama.cpp, PrismML fork -- required for its PQ2_0 ternary GGUF type",
    "recursivesi-flint": _ALT_RECIPE_NOTE % "SGLang, the only engine Flint supports",
    "thinkingmachines-inkling-2-mini":
        "Served on the standard vLLM engine but with vLLM's own DGX Spark recipe for this model, "
        "which -- unlike every other vLLM row -- turns on speculative decoding (DSpark, a draft "
        "head shipped inside the official checkpoint), so its decode speed is not plain "
        "autoregressive like the rest. Its -nothink row uses reasoning_effort=\"none\" (the model's "
        "own minimum; per its model card this lowers but does not fully disable reasoning). Its "
        "low agent (orchestrator/Hermes) scores are mostly real behaviour under single-turn "
        "grading: it calls one tool and waits for the result, or asks for a missing date, rather "
        "than chaining every call in one reply. See METHODOLOGY.md.",
    "qwen-qwen4-35b-a3b":
        "Full-precision BF16 checkpoint, served on vLLM's own Qwen4 image with the model's DGX Spark "
        "recipe, which -- like Inkling -- turns on speculative decoding (MTP, a draft head inside the "
        "official checkpoint), so decode speed is not plain autoregressive. BF16 only just fits: its "
        "106GiB of weights (incl. a 38GiB n-gram table kept in GPU memory) leave ~46K tokens of KV "
        "cache, so it was served at a 32K context (not 262K) with a smaller 4096-token prefill chunk, "
        "which caps the long-context sweep at 16K and limits how many long conversations fit at once. "
        "The official FP8/NVFP4 builds would not have these limits. See METHODOLOGY.md.",
})


def caveat_for(label):
    """KNOWN_CAVEATS lookup that treats a model's -nothink companion entry like its base entry."""
    if label in KNOWN_CAVEATS:
        return label
    base = label[:-len("-nothink")] if label.endswith("-nothink") else None
    return base if base in KNOWN_CAVEATS else None


# Validated 8-slot categorical palette (light, dark) -- CVD-safe adjacent-pair ordering, see
# dataviz skill's references/palette.md. Used for section accents and "Best for..." badges;
# never cycled within one chart/table, only reused across unrelated section headers.
CAT_COLORS = [
    ("#2a78d6", "#3987e5"),  # 1 blue
    ("#eb6834", "#d95926"),  # 2 orange
    ("#1baf7a", "#199e70"),  # 3 aqua
    ("#eda100", "#c98500"),  # 4 yellow
    ("#e87ba4", "#d55181"),  # 5 magenta
    ("#008300", "#008300"),  # 6 green
    ("#4a3aa7", "#9085e9"),  # 7 violet
    ("#e34948", "#e66767"),  # 8 red
]


def _load_logo_inline():
    """Reads assets/logo.svg and strips its fixed width/height so a wrapping element (with its
    own CSS size) controls how big it renders -- same SVG, works at any size in the page."""
    try:
        with open(LOGO_PATH) as f:
            svg = f.read()
    except OSError:
        return ""
    return re.sub(r'\swidth="256"\sheight="256"', "", svg, count=1)


def _cat_badge(idx, text):
    slot = (idx % len(CAT_COLORS)) + 1
    return f'<span class="cat-badge cat-{slot}">{html.escape(text)}</span>'


def load_rows(csv_path):
    with open(csv_path, newline="") as f:
        return list(csv.DictReader(f))


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _approx_size_b(model_name):
    """Best-effort parameter count in billions parsed from the model name (e.g. '...-70B...',
    '...-35B-A3B...' -> 35.0). Used only for the leaderboard's smallest/largest-fit callout."""
    n = (model_name or "").lower()
    for key, (size_b, _) in KNOWN_MODEL_FACTS.items():
        if key in n:
            return size_b
    m = re.search(r"(\d+(?:\.\d+)?)B", model_name or "", re.IGNORECASE)
    return float(m.group(1)) if m else None


# Size/format for repos whose name carries neither (checked against the model card), keyed by a
# lowercase substring of the repo name.
KNOWN_MODEL_FACTS = {
    "thinkingmachines/inkling-2-mini": (26.4, "NVFP4 + MXFP8 mixed (4/8-bit)"),
}


def _precision(model_name):
    """Best-effort compression format parsed from the model name -- plain-language answer to
    'is this the small/fast version or the full-size one'."""
    n = (model_name or "").lower()
    for key, (_, precision) in KNOWN_MODEL_FACTS.items():
        if key in n:
            return precision
    if "nvfp4" in n:
        return "NVFP4 (4-bit)"
    if "awq" in n:
        return "AWQ (4-bit)"
    if "gptq" in n:
        return "GPTQ (4-bit)"
    if "mxfp4" in n:
        return "MXFP4 (4-bit)"
    if "fp8" in n:
        return "FP8 (8-bit)"
    if "int8" in n:
        return "INT8 (8-bit)"
    return "BF16 (full size)"


def _fmt_context(n):
    if not n:
        return "—"
    return f"{n // 1024}K tokens" if n >= 1024 else f"{n} tokens"


def build_entries(rows):
    by_label = defaultdict(list)
    for r in rows:
        by_label[r["label"]].append(r)

    entries = []
    for label, rs in by_label.items():
        model = next((r["model"] for r in rs if r.get("model")), "")
        timestamp = max(r["timestamp"] for r in rs if r.get("timestamp"))
        e = {"label": label, "model": model, "timestamp": timestamp, "size_b": _approx_size_b(model),
             "precision": _precision(model)}

        for k in ("quality", "reliability", "efficiency", "responsiveness", "localscore"):
            vals = [_num(r["value"]) for r in rs
                     if r["cmd"] == "eval" and r["profile_or_workload"] == "overall" and r["metric"] == k]
            vals = [v for v in vals if v is not None]
            e[k] = vals[-1] if vals else None

        # Peak concurrency actually tested per profile -- straight off the capacity_ceiling row's
        # own `concurrency` column, which spark_bench_plus.py already sets to "how far this sweep
        # got" (the break point if it broke, otherwise the last level in the list) before we ever
        # touch it. No extra derivation: just the largest number of parallel requests this profile
        # was actually pushed to during testing.
        ceilings = {}
        for r in rs:
            if r["cmd"] in ("capacity", "hermes") and r["metric"] == "capacity_ceiling":
                c = _num(r["concurrency"])
                if c is not None and c > 0:
                    ceilings[r["profile_or_workload"]] = int(c)
        e["ceilings"] = ceilings

        passes = {}
        for r in rs:
            if r["cmd"] in ("tier3", "checks") and r["metric"] == "pass":
                v = _num(r["value"])
                if v is not None:
                    passes[r["profile_or_workload"]] = v
        e["tier3_pass"] = passes

        tps_vals = [_num(r["value"]) for r in rs if r["metric"] == "decode_tps"]
        tps_vals = [v for v in tps_vals if v is not None]
        e["decode_tps"] = sum(tps_vals) / len(tps_vals) if tps_vals else None

        # Practical limits, from tier2's context probe (see ops/run_bench_loop.py's
        # context_probe_list) -- the real "how big a document can this model actually handle on
        # this box" and "how fast is it at its best" numbers, not averages across every run.
        tier2_rows = [r for r in rs if r["cmd"] in ("tier2", "speed")]
        ok_contexts = sorted({int(_num(r["context"])) for r in tier2_rows
                               if r["metric"] == "decode_tps" and _num(r["context"]) is not None})
        e["max_context_ok"] = ok_contexts[-1] if ok_contexts else None
        peak_tps_vals = [_num(r["value"]) for r in tier2_rows if r["metric"] == "decode_tps"]
        peak_tps_vals = [v for v in peak_tps_vals if v is not None]
        e["peak_decode_tps"] = max(peak_tps_vals) if peak_tps_vals else None

        # Context-scaling series: decode_tps at each tested context size, scoped to the LATEST
        # `speed` run's run_id only -- a label accumulates speed rows across every re-run same as
        # capacity's coding_accuracy did (see that field's fix above), so without this scoping a
        # smallest/largest-context comparison could silently mix an old run's number with a fresh
        # one. Used to answer "does this model's speed hold up as context grows, or fall off a
        # cliff" -- a different question from peak_decode_tps (fastest single number seen anywhere)
        # or decode_tps (blended average across every command, not just this controlled sweep).
        ctx_candidates = [(r["run_id"], r["timestamp"], int(_num(r["context"])), _num(r["value"]))
                           for r in tier2_rows if r["metric"] == "decode_tps"
                           and _num(r["context"]) is not None and _num(r["value"]) is not None]
        e["context_scaling"] = []
        e["ctx_stability_pct"] = None
        if ctx_candidates:
            latest_run_id = max(ctx_candidates, key=lambda c: c[1])[0]
            series = sorted({(c[2], c[3]) for c in ctx_candidates if c[0] == latest_run_id})
            e["context_scaling"] = series
            # Only compare endpoints that agree on whether hidden reasoning ran. decode_tps divides
            # completion_tokens (which include reasoning tokens) by the window after the first
            # VISIBLE token, so a point where the model thought first and then answered briefly
            # reads as several times faster than a no-reasoning point at another context.
            # Confirmed 2026-12-04: Qwen/Qwen4-35B-A3B's sweep had no reasoning at 4K (31 tok/s)
            # and 6s of reasoning at 16K (138 tok/s) -> a bogus "441% stability".
            reasoned_ctx = {int(_num(r["context"])) for r in tier2_rows
                            if r["run_id"] == latest_run_id and r["metric"] == "reasoning_ms"
                            and _num(r["context"]) is not None and (_num(r["value"]) or 0) > 200}
            if len(series) >= 2 and (series[0][0] in reasoned_ctx) == (series[-1][0] in reasoned_ctx):
                smallest_tps, largest_tps = series[0][1], series[-1][1]
                e["ctx_stability_pct"] = (100.0 * largest_tps / smallest_tps) if smallest_tps else None

        # Reasoning observed anywhere for this label -- not a single stored flag anywhere in the
        # CSV (probe_is_reasoning's result isn't persisted), so derived empirically from any
        # measured reasoning_ms/domain_reasoning_ms/reasoning_p50_ms > 200ms across ANY command.
        # Deliberately checks every command, not just eval's domain_reasoning_ms -- confirmed
        # directly that at least one label (nvidia-qwen36-27b-nvfp4) has reasoning_ms recorded on
        # its checks/hermes rows but, for reasons not fully root-caused, no domain-level rows from
        # its own eval run -- checking eval alone would misclassify it as non-reasoning.
        reasoning_signal = False
        for r in rs:
            if r["metric"] in ("reasoning_ms", "domain_reasoning_ms", "reasoning_p50_ms"):
                v = _num(r["value"])
                if v is not None and v > 200:
                    reasoning_signal = True
                    break
        e["is_reasoning_observed"] = reasoning_signal

        # Detailed single-stream numbers, previously computed but never surfaced past the
        # per-run markdown file -- TTFT/TPOT at the smallest tested context (best case), peak
        # prefill throughput (fastest prompt-processing seen).
        def _tier2_metric_at_min_context(metric):
            candidates = [(int(_num(r["context"])), _num(r["value"])) for r in tier2_rows
                          if r["metric"] == metric and _num(r["context"]) is not None
                          and _num(r["value"]) is not None]
            if not candidates:
                return None
            return min(candidates, key=lambda c: c[0])[1]

        e["ttft_ms"] = _tier2_metric_at_min_context("ttft_ms")
        e["tpot_ms"] = _tier2_metric_at_min_context("tpot_ms")
        prefill_vals = [_num(r["value"]) for r in tier2_rows if r["metric"] == "prefill_tps"]
        prefill_vals = [v for v in prefill_vals if v is not None]
        e["peak_prefill_tps"] = max(prefill_vals) if prefill_vals else None

        # The actual --gpu-memory-utilization this model was served at (from capacity/hermes
        # rows, which record it directly) -- distinct from any other model's value, since
        # different runs can use different levels.
        gpu_utils = [_num(r["gpu_util"]) for r in rs if r["cmd"] in ("capacity", "hermes")]
        gpu_utils = [v for v in gpu_utils if v is not None]
        e["gpu_util"] = gpu_utils[-1] if gpu_utils else None

        # Real machine telemetry sampled during this model's run (see ops/run_bench_loop.py's
        # GpuTelemetry) -- not present for runs from before that was added.
        telemetry_rows = [r for r in rs if r["cmd"] == "telemetry"]
        for metric in ("peak_gpu_util_pct", "avg_gpu_util_pct", "peak_mem_used_gb",
                       "peak_mem_pct", "peak_temp_c", "peak_power_w"):
            vals = [_num(r["value"]) for r in telemetry_rows if r["metric"] == metric]
            vals = [v for v in vals if v is not None]
            e[metric] = vals[-1] if vals else None

        # Headline "how many concurrent users" number: the peak concurrency tested, from the
        # `capacity` command's three profiles (orchestrator/coding_agent/chat_agent) only --
        # they all share the same fixed 1..32 sweep, so they're directly comparable to each
        # other. `hermes` uses its own much wider auto-escalating range (up to 256) and is
        # reported separately, in the Hermes Score section.
        capacity_ceilings = [v for p, v in e["ceilings"].items() if p in ("orchestrator", "coding_agent", "chat_agent")]
        e["max_concurrent"] = max(capacity_ceilings) if capacity_ceilings else None

        for k in ("quality", "capacity_norm", "responsiveness_norm", "hermes_score"):
            vals = [_num(r["value"]) for r in rs
                     if r["cmd"] == "hermes" and r["profile_or_workload"] == "hermes" and r["metric"] == k]
            vals = [v for v in vals if v is not None]
            e[f"hermes_{k}"] = vals[-1] if vals else None

        # A row exists whenever ANY command ran for this label -- but early/legacy runs (before
        # eval+capacity were added to the automated loop) may only have a `speed` pass, with no
        # real quality or capacity data. Surface that plainly instead of showing a ranked-looking
        # row with mostly blanks.
        e["status"] = ("complete" if (e["localscore"] is not None or e["hermes_hermes_score"] is not None)
                        else "partial")

        # Per-domain eval quality (tool_use, structured, safety, etc. -- see eval_scenarios.py's
        # SCENARIOS list for the full domain set) -- raw material for "best model AT X" views
        # that don't fold everything into one composite number. Excludes profile_or_workload==
        # "overall", which is the aggregate LocalScore row, not a domain. Recorded by run_eval's
        # "Domain breakdown" section as metric="domain_quality" (not "quality" -- that name is
        # reserved for the "overall" row's LocalScore component).
        domain_quality = {}
        for r in rs:
            if r["cmd"] == "eval" and r["metric"] == "domain_quality":
                v = _num(r["value"])
                if v is not None:
                    domain_quality[r["profile_or_workload"]] = v
        e["domain_quality"] = domain_quality
        e["tool_use_quality"] = domain_quality.get("tool_use")

        # Coding accuracy at the LOWEST concurrency tested on the coding_agent profile -- as
        # close to a single-user "can it actually write correct code" reading as capacity data
        # gets, deliberately excluding what happens to accuracy under load (that's what the
        # capacity ceiling numbers are for).
        #
        # Scoped to the latest capacity run's run_id -- a label accumulates rows across every
        # re-run of this model, and re-running always re-tests concurrency=1, so without this
        # scoping min() over (concurrency, accuracy) ties on concurrency across runs and Python's
        # min() keeps the FIRST (i.e. oldest, since the CSV is append-only) match. Confirmed this
        # silently showed a fresh 100%-accuracy run as 0% (nvidia/Qwen3.6-27B-NVFP4, stale July
        # row) and a fresh 0% run as 100% (nvidia/Qwen3.6-35B-A3B-NVFP4, the very model this
        # picked as the board's "Best at coding" winner) after the 2026-08-15 methodology_v2
        # re-score gave every model a new capacity run alongside its old ones.
        coding_candidates = [(r["run_id"], r["timestamp"], int(r["concurrency"]), _num(r["value"]))
                              for r in rs
                              if r["cmd"] == "capacity" and r["profile_or_workload"] == "coding_agent"
                              and r["metric"] == "accuracy" and _num(r["value"]) is not None
                              and str(r["concurrency"]).isdigit()]
        if coding_candidates:
            latest_run_id = max(coding_candidates, key=lambda c: c[1])[0]
            latest_rows = [(c[2], c[3]) for c in coding_candidates if c[0] == latest_run_id]
            e["coding_accuracy"] = min(latest_rows, key=lambda c: c[0])[1] * 100
        else:
            e["coding_accuracy"] = None

        # Load time (see ops/run_bench_loop.py's write_load_time) -- how long from `vllm serve`
        # to answering, the real cold-start cost of switching to this model.
        load_vals = [_num(r["value"]) for r in rs if r["cmd"] == "startup" and r["metric"] == "load_time_s"]
        load_vals = [v for v in load_vals if v is not None]
        e["load_time_s"] = load_vals[-1] if load_vals else None

        entries.append(e)
    return entries


def _base_model_name(model):
    """Strip the publisher/org prefix (e.g. "nvidia/Qwen3.6-35B-A3B-NVFP4" -> "Qwen3.6-35B-A3B-NVFP4")
    so different publishers' releases of the same underlying model, and different serving variants
    of the same release (-nothink, -boosted), are recognized as the same base model."""
    if not model:
        return model
    return model.split("/", 1)[-1]


def _thinking_variant(label):
    """"nothink" if this label is a hidden-reasoning-disabled entry (label ends "-nothink",
    including "-boosted-nothink"), else "thinking" -- covers both the model's real default
    behavior and any "-boosted"-style tuning of it. Thinking-on and thinking-off are genuinely
    different, both-real ways to run a reasoning model (2026-08-14 methodology note), so dedup
    must never collapse them into each other even though everything else about dedup should
    collapse near-duplicates of the SAME variant."""
    return "nothink" if label.endswith("-nothink") else "thinking"


def _reasoning_tag(e):
    """" (reasoning: ON)" / " (reasoning: OFF)" for a reasoning-capable model, "" otherwise --
    for every place a model name appears WITHOUT its label alongside it (champion cards, best-for
    picks, bar charts): the label already disambiguates thinking-on vs -nothink in the full
    tables, but a bare model name in a card/chart doesn't, and a reader can't tell "LocalScore 92"
    belongs to the thinking-OFF entry from the name alone. Only tags models where it's actually
    ambiguous -- a non-reasoning model gets no tag, since there's nothing to disambiguate.

    "-nothink" labels are always tagged OFF unconditionally -- that suffix is only ever appended
    when a reasoning probe already confirmed the model at launch time (see METHODOLOGY.md), so the
    label itself is definitive proof, no measurement needed. Everything else falls back to
    is_reasoning_observed (derived from actually-measured reasoning time) so a thinking-ON default
    entry still gets tagged even for model families a name guess would've missed (Nemotron).
    Confirmed directly this was needed: an older "-boosted-nothink" exploratory run predates the
    reasoning_ms instrumentation entirely, so it has zero measured reasoning data despite
    definitely being a thinking-disabled run -- relying on is_reasoning_observed alone silently
    dropped the tag for the board's own #1 overall entry."""
    if e["label"].endswith("-nothink"):
        return " (reasoning: OFF)"
    return " (reasoning: ON)" if e.get("is_reasoning_observed") else ""


def dedup_by_base_model(entries):
    """Keep only the highest-LocalScore entry per (base model name, thinking variant) -- when the
    same underlying model shows up more than once at the SAME thinking variant (different
    publisher, e.g. nvidia/ vs unsloth/ of the same release; or a redundant -boosted tuning of the
    same variant), only the best-scoring one is shown on the leaderboard. Explicitly does NOT
    collapse a model's thinking-on entry into its -nothink entry, or vice versa -- those are kept
    as separate rows on purpose (2026-08-16 instruction), since for a reasoning model they're
    different real configurations with genuinely different scores, not duplicates of each other.
    A display-time filter here, not a change to the underlying CSV, so nothing measured is lost,
    just not all shown at once."""
    best = {}
    for e in entries:
        key = (_base_model_name(e["model"]), _thinking_variant(e["label"]))
        score = e["localscore"] if e["localscore"] is not None else -1.0
        cur = best.get(key)
        cur_score = (cur["localscore"] if cur and cur["localscore"] is not None else -1.0)
        if cur is None or score > cur_score:
            best[key] = e
    return list(best.values())


def fmt(v, digits=1):
    return "—" if v is None else f"{v:.{digits}f}"


def render_overall(entries):
    lines = [
        "## Overall quality ranking\n",
        "*General-purpose accuracy across 22 graded tasks (tool use, coding, safety, "
        "instruction-following, and more). `LocalScore` is one 0-100 number combining how often "
        "the model got the task right (Quality), how consistent it was across repeats "
        "(Reliability), how good its accuracy-per-token was (Efficiency), and how fast it started "
        "responding (Responsiveness). `avg tok/s` is a blended average across every decode-speed "
        "reading recorded for this model — short quick tasks and long-context runs together — so "
        "it can land well below a model's best-case number; that peak (fastest single run) is what "
        "the \"Fastest\" category in Best model for... and the \"Decode peak\" column further down "
        "use instead.*\n",
        "| model | label | LocalScore | Quality | Reliability | Efficiency | Responsiveness | avg tok/s | last run |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    ranked = sorted(entries, key=lambda e: (e["localscore"] is None, -(e["localscore"] or 0)))
    caveat_labels = []
    for e in ranked:
        star = ""
        if caveat_for(e["label"]):
            star = "*"
            if caveat_for(e["label"]) not in caveat_labels:
                caveat_labels.append(caveat_for(e["label"]))
        lines.append(
            f"| {e['model'] or '—'}{star} | {e['label']} | {fmt(e['localscore'])} | {fmt(e['quality'])} | "
            f"{fmt(e['reliability'])} | {fmt(e['efficiency'])} | {fmt(e['responsiveness'])} | "
            f"{fmt(e['decode_tps'])} | {e['timestamp']} |"
        )
    if caveat_labels:
        lines.append("")
        for lbl in caveat_labels:
            lines.append(f"\\* {KNOWN_CAVEATS[lbl]}")
    return "\n".join(lines) + "\n"


def render_orchestrator(entries):
    lines = [
        "## How many people can use it at once\n",
        "*The peak number of simultaneous requests of that traffic type this box was actually "
        "tested against — `orchestrator` is multi-step tool-chain traffic (the shape an "
        "autonomous agent sends), `coding_agent` is code-generation requests, `chat_agent` is "
        "casual back-and-forth conversation. All three are swept over the same concurrency "
        "levels (1, 2, 4, 8, 16, 32), so the numbers are directly comparable to each other.*\n",
        "| model | label | tool-chain agents | coding agents | chat sessions | tool-calling works? |",
        "|---|---|---:|---:|---:|:---:|",
    ]
    ranked = sorted(entries, key=lambda e: -(e["ceilings"].get("orchestrator") or -1))
    for e in ranked:
        c = e["ceilings"]
        tc = e["tier3_pass"].get("tool_call")
        tc_s = "✅" if tc == 1.0 else ("❌" if tc == 0.0 else "—")
        lines.append(
            f"| {e['model'] or '—'} | {e['label']} | {c.get('orchestrator') or '—'} | "
            f"{c.get('coding_agent') or '—'} | {c.get('chat_agent') or '—'} | {tc_s} |"
        )
    return "\n".join(lines) + "\n"


def render_hermes(entries):
    hermes_entries = [e for e in entries if e.get("hermes_hermes_score") is not None]
    lines = [
        "## Hermes Benchmark — best model for a personal-agent harness\n",
        "*One 0-100 number for \"how good would this model be behind a Hermes-style personal "
        "agent\": 50% how well it actually completes real agent tasks (tool use, web search, "
        "remembering things across a conversation), 30% how many concurrent sessions it "
        "handles without breaking, 20% how quickly it starts responding. `Quality` here is a "
        "*different* 7-task set from the Overall table's 22-task `Quality` above, and "
        "`Responsiveness` here is baseline time-to-first-token only (not the Overall table's "
        "total-reply-time version) — see the glossary on the HTML leaderboard for the full "
        "breakdown.*\n",
    ]
    if not hermes_entries:
        lines.append("_No `hermes` benchmark runs recorded yet._\n")
        return "\n".join(lines) + "\n"

    lines += [
        "| model | label | Hermes Score | Quality | Capacity | Responsiveness | approx size |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    ranked = sorted(hermes_entries, key=lambda e: -(e["hermes_hermes_score"] or 0))
    for e in ranked:
        size = f"{e['size_b']:.0f}B" if e.get("size_b") else "—"
        lines.append(
            f"| {e['model'] or '—'} | {e['label']} | {fmt(e['hermes_hermes_score'])} | "
            f"{fmt(e['hermes_quality'])} | {fmt(e['hermes_capacity_norm'])} | "
            f"{fmt(e['hermes_responsiveness_norm'])} | {size} |"
        )
    lines.append("")

    passing = [e for e in hermes_entries if (e["hermes_hermes_score"] or 0) >= 70 and e.get("size_b")]
    if passing:
        smallest = min(passing, key=lambda e: e["size_b"])
        largest = max(passing, key=lambda e: e["size_b"])
        lines.append(
            f"**Smallest model that's actually good enough (70+/100):** {smallest['model']}{_reasoning_tag(smallest)} "
            f"(~{smallest['size_b']:.0f}B, score {smallest['hermes_hermes_score']:.1f}) — the one "
            f"to reach for if you're tight on memory.  "
        )
        lines.append(
            f"**Largest model tested:** {largest['model']}{_reasoning_tag(largest)} "
            f"(~{largest['size_b']:.0f}B, score {largest['hermes_hermes_score']:.1f}) — the "
            f"highest-quality option this box can run.\n"
        )
    return "\n".join(lines) + "\n"


def render_context_scaling(entries):
    """Does decode speed hold up as the prompt gets longer, or fall off a cliff? Different
    question from peak_decode_tps (fastest single number seen anywhere, no matter the context)
    or the Overall table's blended avg tok/s (mixes short and long-context readings together) --
    this isolates the shape of the curve for each model specifically, scoped to its own most
    recent `speed` sweep (see build_entries' context_scaling field for why that scoping matters).
    Added 2026-08-16 per direct request: "as context size increases, which models stay stable and
    which downgrade" -- plus a reasoning vs non-reasoning split, since hidden reasoning is a
    plausible confound (a reasoning model's answer length, and therefore its measured decode
    window, can vary by task independent of prompt length in a way a non-reasoning model's doesn't).
    """
    scaling_entries = [e for e in entries if e.get("ctx_stability_pct") is not None]
    lines = [
        "## Context scaling — does speed hold up as documents get longer?\n",
        "*Same-model decode speed at its smallest vs. largest tested context, both from the same "
        "`speed` sweep run (not mixed across old and new runs). `Stability` is "
        "`100 × (tok/s at largest context) / (tok/s at smallest context)` — 100% means no "
        "slowdown at all as the prompt grows; a low number means the model falls off hard on long "
        "documents even though it might look fine on a short prompt. `Peak (any context)` is the "
        "single fastest decode_tps ever recorded for this model at any context size, with no "
        "quality filter — the honest answer to \"how fast can this thing go, period.\" "
        "`reasoning?` is derived from whether any measured reasoning time was ever recorded for "
        "this label (checks/eval/hermes commands), not a name guess.*\n",
    ]
    if not scaling_entries:
        lines.append("_No models with multi-context `speed` sweeps recorded yet._\n")
        return "\n".join(lines) + "\n"

    lines += [
        "| model | label | reasoning? | @ smallest ctx | @ largest ctx | stability | peak (any context) |",
        "|---|---|:---:|---:|---:|---:|---:|",
    ]
    ranked = sorted(scaling_entries, key=lambda e: -(e["ctx_stability_pct"] or 0))
    for e in ranked:
        series = e["context_scaling"]
        lo_ctx, lo_tps = series[0]
        hi_ctx, hi_tps = series[-1]
        # -nothink and thinking-on entries share the same `model` name -- confirmed directly this
        # session that they can have wildly different stability curves (e.g.
        # nvidia/Qwen3.6-27B-NVFP4: 80% thinking-off vs 20% thinking-on), so the label is not
        # optional here the way it might look in a table that only ever has one row per model.
        r_tag = "🧠 yes" if e["is_reasoning_observed"] else "no"
        lines.append(
            f"| {e['model'] or '—'} | {e['label']} | {r_tag} | {lo_tps:.0f} tok/s @{_fmt_context(lo_ctx)} | "
            f"{hi_tps:.0f} tok/s @{_fmt_context(hi_ctx)} | {e['ctx_stability_pct']:.0f}% | "
            f"{fmt(e.get('peak_decode_tps'), 0)} tok/s |"
        )
    lines.append("")

    reasoning_group = [e["ctx_stability_pct"] for e in scaling_entries if e["is_reasoning_observed"]]
    nonreasoning_group = [e["ctx_stability_pct"] for e in scaling_entries if not e["is_reasoning_observed"]]
    if reasoning_group and nonreasoning_group:
        r_avg = sum(reasoning_group) / len(reasoning_group)
        nr_avg = sum(nonreasoning_group) / len(nonreasoning_group)
        lines.append(
            f"**Reasoning models average stability: {r_avg:.0f}%** (n={len(reasoning_group)}) vs. "
            f"**non-reasoning models: {nr_avg:.0f}%** (n={len(nonreasoning_group)}) — "
            + ("reasoning models degrade more at long context on this box.\n" if r_avg < nr_avg
               else "no clear gap between the two groups on this box.\n")
        )

    most_stable = max(scaling_entries, key=lambda e: e["ctx_stability_pct"])
    fastest_peak = max((e for e in entries if e.get("peak_decode_tps")),
                        key=lambda e: e["peak_decode_tps"], default=None)
    lines.append(
        f"**Most stable at long context:** {most_stable['model']} ({most_stable['label']}) "
        f"({most_stable['ctx_stability_pct']:.0f}% stability) — the pick for a harness that "
        f"regularly hands over long documents, not just short prompts.  "
    )
    if fastest_peak:
        lines.append(
            f"**Fastest single-context peak (no quality filter):** {fastest_peak['model']} "
            f"({fastest_peak['label']}) ({fastest_peak['peak_decode_tps']:.0f} tok/s) — the raw "
            f"ceiling, irrespective of whether the answer was actually any good.\n"
        )
    return "\n".join(lines) + "\n"


# "Best model for..." categories -- deliberately separate from the composite LocalScore/Hermes
# Score views above. Same idea as picking a car for towing vs. a car for fuel economy: one
# "best overall" number can't answer "which model should I use if I specifically care about X",
# so these pick a winner per named use case instead, straight from the same raw per-model data
# already recorded -- no new benchmarking needed to add, remove, or redefine a category here.
# (title, description, eligibility filter, sort field, sort direction, metric label+formatter)
CATEGORIES = [
    ("Fastest (with real answers, not just fast garbage)",
     "Highest peak decode speed among models that still cleared a basic quality bar (Quality "
     "≥ 50/100) -- the pick when speed is what you care about most, as long as it's not "
     "getting things wrong to get there.",
     lambda e: (e.get("quality") or 0) >= 50 and e.get("peak_decode_tps") is not None,
     lambda e: e["peak_decode_tps"], "peak_decode_tps", "{:.0f} tok/s"),
    ("Most accurate (that isn't painfully slow)",
     "Highest Quality score among models still doing at least 20 tokens/sec -- the pick when "
     "correctness matters most and you just need it to not crawl.",
     lambda e: (e.get("peak_decode_tps") or 0) >= 20 and e.get("quality") is not None,
     lambda e: e["quality"], "quality", "{:.0f}/100 quality"),
    ("Best at coding",
     "Highest code-generation accuracy (exec-verified against test cases), speed not "
     "considered at all -- the pick for a coding assistant specifically.",
     lambda e: e.get("coding_accuracy") is not None,
     lambda e: e["coding_accuracy"], "coding_accuracy", "{:.0f}% coding accuracy"),
    ("Best at tool calling",
     "Highest tool-use accuracy from the graded eval suite -- the pick for anything agentic "
     "that lives or dies on correctly calling functions.",
     lambda e: e.get("tool_use_quality") is not None,
     lambda e: e["tool_use_quality"], "tool_use_quality", "{:.0f}/100 tool-use quality"),
    ("Best for a Hermes-style personal agent",
     "Highest Hermes Score -- see the dedicated section below for the full breakdown.",
     lambda e: e.get("hermes_hermes_score") is not None,
     lambda e: e["hermes_hermes_score"], "hermes_hermes_score", "{:.0f}/100 Hermes Score"),
    ("Best at agentic/autonomous planning",
     "Highest score on the eval suite's autonomous_planning domain -- not told the exact steps, "
     "just a goal and a toolbox; the pick for a harness that needs the model to figure out its "
     "own plan, not just follow one.",
     lambda e: e.get("domain_quality", {}).get("autonomous_planning") is not None,
     lambda e: e["domain_quality"]["autonomous_planning"], "autonomous_planning",
     "{:.0f}/100 planning quality"),
    ("Most concurrent agent sessions",
     "Highest orchestrator capacity ceiling -- the pick when you need to share one box across "
     "the most simultaneous tool-chain agent sessions, not just serve one well.",
     lambda e: e.get("ceilings", {}).get("orchestrator") is not None,
     lambda e: e["ceilings"]["orchestrator"], "orchestrator_ceiling", "{:.0f} concurrent"),
    ("Best for long documents",
     "Highest score on the eval suite's long_context (needle-in-haystack) domain -- the pick "
     "for summarizing or answering questions about long documents, not just short chats.",
     lambda e: e.get("domain_quality", {}).get("long_context") is not None,
     lambda e: e["domain_quality"]["long_context"], "long_context", "{:.0f}/100 recall"),
    ("Best for structured/JSON output",
     "Highest score on the eval suite's structured domain -- the pick for a harness that parses "
     "the model's output programmatically and can't tolerate malformed JSON.",
     lambda e: e.get("domain_quality", {}).get("structured") is not None,
     lambda e: e["domain_quality"]["structured"], "structured", "{:.0f}/100 structured quality"),
]


# Top-5-per-metric bar charts -- a faster-to-scan visual companion to the detail tables below,
# not a replacement: each one ranks every model with data for that single metric and shows the
# top 5. (title, subtitle, value getter, value formatter, unit label for the panel)
STATS_CHARTS = [
    ("Overall quality", "LocalScore, 0-100", lambda e: e.get("localscore"), lambda v: f"{v:.1f}", "/100"),
    ("Agent-harness fitness", "Hermes Score, 0-100", lambda e: e.get("hermes_hermes_score"), lambda v: f"{v:.1f}", "/100"),
    ("Peak decode speed", "best-case tok/s, single stream", lambda e: e.get("peak_decode_tps"), lambda v: f"{v:.0f}", "tok/s"),
    ("Average decode speed", "blended across mixed workloads", lambda e: e.get("decode_tps"), lambda v: f"{v:.0f}", "tok/s"),
    ("Prompt-processing speed", "peak prefill tok/s", lambda e: e.get("peak_prefill_tps"), lambda v: f"{v:.0f}", "tok/s"),
    ("Coding accuracy", "exec-verified, lowest concurrency tested", lambda e: e.get("coding_accuracy"), lambda v: f"{v:.0f}", "%"),
    ("Tool-use quality", "graded eval domain, 0-100", lambda e: e.get("tool_use_quality"), lambda v: f"{v:.0f}", "/100"),
    ("Concurrent tool-chain sessions", "orchestrator-shaped traffic", lambda e: e.get("ceilings", {}).get("orchestrator"),
     lambda v: f"{v:.0f}", "concurrent"),
]


def best_for_category(entries, spec):
    _, _, eligible, sort_key, _, _ = spec
    candidates = [e for e in entries if eligible(e)]
    if not candidates:
        return None
    return max(candidates, key=sort_key)


def render_champions(entries):
    """No.1 overall (LocalScore) and No.1 agent-harness (Hermes Score) picks, with a plain-
    language 'which one should I use' note -- markdown counterpart to the HTML champion cards."""
    overall_ranked = sorted(entries, key=lambda e: (e["localscore"] is None, -(e["localscore"] or 0)))
    hermes_entries = [e for e in entries if e.get("hermes_hermes_score") is not None]
    hermes_ranked = sorted(hermes_entries, key=lambda e: -(e["hermes_hermes_score"] or 0))
    top_local = overall_ranked[0] if overall_ranked and overall_ranked[0].get("localscore") is not None else None
    top_hermes = hermes_ranked[0] if hermes_ranked else None

    lines = ["## No.1 picks\n"]
    if not top_local and not top_hermes:
        lines.append("_Run a benchmark to see the No.1 picks here._\n")
        return "\n".join(lines) + "\n"

    if top_local:
        lines.append(f"**🏆 No.1 overall quality:** {top_local['model']}{_reasoning_tag(top_local)} — LocalScore {fmt(top_local['localscore'])}/100")
        for b in _overall_highlights(top_local):
            lines.append(f"  - {b}")
    if top_hermes:
        lines.append(f"\n**🤖 No.1 for a personal-agent harness:** {top_hermes['model']}{_reasoning_tag(top_hermes)} — Hermes Score {fmt(top_hermes['hermes_hermes_score'])}/100")
        for b in _hermes_highlights(top_hermes):
            lines.append(f"  - {b}")

    lines.append("")
    if top_local and top_hermes and top_local["label"] == top_hermes["label"]:
        lines.append(f"**{top_local['model']}{_reasoning_tag(top_local)}** leads both benchmarks outright right now — the standout "
                      f"pick on this box whether you care about general-purpose accuracy or agent-harness fitness.\n")
    elif top_local and top_hermes:
        lines.append(
            f"**Which one should you use?** For the most broadly accurate model on general tasks "
            f"(coding, instructions, safety, long documents), go with **{top_local['model']}{_reasoning_tag(top_local)}**. For a "
            f"personal-agent harness specifically — tool calls, memory across turns, serving many "
            f"concurrent sessions — **{top_hermes['model']}{_reasoning_tag(top_hermes)}** is the stronger pick; see the Hermes "
            f"Benchmark section below for why.\n"
        )
    return "\n".join(lines) + "\n"


def render_best_for(entries):
    lines = [
        "## Best model for...\n",
        "*Different from the composite scores above on purpose -- these pick a winner for one "
        "specific thing you might care about, straight from the same raw measurements, no "
        "single number trying to represent everything at once. A model can win here and rank "
        "modestly on LocalScore/Hermes Score, or vice versa -- that's the point.*\n",
        "| best for... | winner | why | size |",
        "|---|---|---|---:|",
    ]
    any_winner = False
    for title, desc, eligible, sort_key, metric_key, fmt_str in CATEGORIES:
        winner = best_for_category(entries, (title, desc, eligible, sort_key, metric_key, fmt_str))
        if not winner:
            lines.append(f"| **{title}** | _no qualifying model yet_ | {desc} | — |")
            continue
        any_winner = True
        size = f"{winner['size_b']:.0f}B" if winner.get("size_b") else "—"
        metric_val = fmt_str.format(sort_key(winner))
        lines.append(f"| **{title}** | {winner['model']}{_reasoning_tag(winner)} ({metric_val}) | {desc} | {size} |")
    if not any_winner:
        lines.append("\n_No models have qualifying data for any category yet._")
    return "\n".join(lines) + "\n"


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>dgx_spark_benchy leaderboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  .viz-root {{
    color-scheme: light;
    --page:        #f9f9f7;
    --surface-1:   #fcfcfb;
    --text-primary:   #0b0b0b;
    --text-secondary: #52514e;
    --text-muted:     #898781;
    --border:      rgba(11,11,11,0.10);
    --gridline:    #e1e0d9;
    --series-1:    #2a78d6;
    --series-1-wash: #eaf1fb;
    --good:        #0ca30c;
    --good-wash:   #e8f7e8;
    --warning:     #b8790a;
    --warning-wash:#fdf2e0;
    --brand-1: #38bdf8; --brand-2: #a78bfa;
    --cat-1: #2a78d6; --cat-2: #eb6834; --cat-3: #1baf7a; --cat-4: #eda100;
    --cat-5: #e87ba4; --cat-6: #008300; --cat-7: #4a3aa7; --cat-8: #e34948;
  }}
  @media (prefers-color-scheme: dark) {{
    :root:where(:not([data-theme="light"])) .viz-root {{
      color-scheme: dark;
      --page:        #0a0a0d;
      --surface-1:   #16171c;
      --text-primary:   #ffffff;
      --text-secondary: #c3c2b7;
      --text-muted:     #8b8a84;
      --border:      rgba(255,255,255,0.10);
      --gridline:    #2c2c2a;
      --series-1:    #3987e5;
      --series-1-wash: #1a2634;
      --good:        #0ca30c;
      --good-wash:   #12271a;
      --warning:     #d9a441;
      --warning-wash:#2b2213;
      --brand-1: #7dd3fc; --brand-2: #a78bfa;
      --cat-1: #3987e5; --cat-2: #d95926; --cat-3: #199e70; --cat-4: #c98500;
      --cat-5: #d55181; --cat-6: #008300; --cat-7: #9085e9; --cat-8: #e66767;
    }}
  }}
  :root[data-theme="dark"] .viz-root {{
    color-scheme: dark;
    --page:        #0a0a0d;
    --surface-1:   #16171c;
    --text-primary:   #ffffff;
    --text-secondary: #c3c2b7;
    --text-muted:     #8b8a84;
    --border:      rgba(255,255,255,0.10);
    --gridline:    #2c2c2a;
    --series-1:    #3987e5;
    --series-1-wash: #1a2634;
    --good:        #0ca30c;
    --good-wash:   #12271a;
    --warning:     #d9a441;
    --warning-wash:#2b2213;
    --brand-1: #7dd3fc; --brand-2: #a78bfa;
    --cat-1: #3987e5; --cat-2: #d95926; --cat-3: #199e70; --cat-4: #c98500;
    --cat-5: #d55181; --cat-6: #008300; --cat-7: #9085e9; --cat-8: #e66767;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; }}
  .viz-root {{
    font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
    color: var(--text-primary);
    background:
      radial-gradient(ellipse 1000px 600px at 18% 0px, color-mix(in srgb, var(--brand-1) 13%, transparent) 0%, transparent 65%),
      radial-gradient(ellipse 900px 600px at 88% 0px, color-mix(in srgb, var(--brand-2) 11%, transparent) 0%, transparent 65%),
      var(--page);
    background-repeat: no-repeat;
  }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 0 1.25rem 3rem; }}
  header.hero {{ padding: 2.6rem 0 1.6rem; }}
  .brand-row {{ display: flex; align-items: center; gap: 0.9rem; margin-bottom: 0.7rem; }}
  .logo-mark {{ width: 52px; height: 52px; flex: none; display: block; filter: drop-shadow(0 2px 10px color-mix(in srgb, var(--brand-2) 35%, transparent)); }}
  .logo-mark svg {{ width: 100%; height: 100%; display: block; }}
  h1.wordmark {{
    font-size: 2.1rem; font-weight: 800; margin: 0; letter-spacing: -0.02em; line-height: 1.1;
    background: linear-gradient(120deg, var(--brand-1), var(--brand-2));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }}
  .byline {{ color: var(--text-muted); font-size: 0.8rem; margin: 0.2rem 0 0.9rem; }}
  .subtitle {{ color: var(--text-secondary); font-size: 0.98rem; margin: 0 0 0.5rem; max-width: 70ch; line-height: 1.5; }}
  .meta {{ color: var(--text-muted); font-size: 0.8rem; margin: 0 0 1.6rem; }}

  nav.pagenav {{
    position: sticky; top: 0; z-index: 10; background: var(--page);
    border-bottom: 1px solid var(--border); padding: 0.7rem 0; margin-bottom: 1.8rem;
    display: flex; gap: 1.5rem; overflow-x: auto; white-space: nowrap;
  }}
  nav.pagenav a {{
    color: var(--text-secondary); text-decoration: none; font-size: 0.82rem; font-weight: 600;
    display: inline-flex; align-items: center; gap: 0.4rem;
  }}
  nav.pagenav a::before {{
    content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--dot, var(--series-1));
  }}
  nav.pagenav a:hover {{ color: var(--text-primary); }}

  .stat-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.9rem; margin-bottom: 1.6rem; }}
  .stat-tile {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 1rem 1.2rem;
  }}
  .stat-tile .label {{ color: var(--text-muted); font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.04em; margin: 0 0 0.4rem; }}
  .stat-tile .value {{ font-size: 1.3rem; font-weight: 700; font-variant-numeric: tabular-nums; margin: 0 0 0.15rem; }}
  .stat-tile .sub {{ color: var(--text-secondary); font-size: 0.8rem; font-family: ui-monospace, monospace; }}

  .champion-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1rem; margin-bottom: 1rem; }}
  .champion-card {{
    position: relative; overflow: hidden;
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 16px;
    padding: 1.4rem 1.5rem; border-top: 4px solid var(--accent, var(--series-1));
  }}
  .champion-card .kicker {{
    display: flex; align-items: center; gap: 0.45rem; font-size: 0.76rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.05em; color: var(--accent, var(--series-1)); margin: 0 0 0.6rem;
  }}
  .champion-card .kicker .medal {{ font-size: 1rem; }}
  .champion-card .champ-model {{
    font-family: ui-monospace, monospace; font-size: 1.15rem; font-weight: 700; line-height: 1.3;
    color: var(--text-primary); margin: 0 0 0.65rem; word-break: break-word;
  }}
  .champion-card .champ-score-row {{ display: flex; align-items: baseline; gap: 0.5rem; margin-bottom: 0.9rem; }}
  .champion-card .champ-score {{ font-size: 2.4rem; font-weight: 800; font-variant-numeric: tabular-nums; line-height: 1; color: var(--accent, var(--series-1)); }}
  .champion-card .champ-score-label {{ color: var(--text-muted); font-size: 0.82rem; }}
  .champion-card .why-list {{ list-style: none; margin: 0 0 0; padding: 0; display: flex; flex-direction: column; gap: 0.4rem; }}
  .champion-card .why-list li {{
    font-size: 0.83rem; color: var(--text-secondary); line-height: 1.4;
    padding-left: 1.1rem; position: relative;
  }}
  .champion-card .why-list li::before {{
    content: "✓"; position: absolute; left: 0; color: var(--good); font-weight: 700;
  }}
  .compare-note {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 0.9rem 1.2rem; font-size: 0.85rem; color: var(--text-secondary); line-height: 1.55;
    margin-bottom: 1.2rem;
  }}
  .compare-note b {{ color: var(--text-primary); }}

  details.glossary {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 0.8rem 1.2rem; margin-bottom: 2.2rem; font-size: 0.84rem; color: var(--text-secondary);
  }}
  details.glossary summary {{
    cursor: pointer; font-weight: 700; color: var(--text-primary); list-style: none;
    display: flex; align-items: center; gap: 0.5rem; padding: 0.2rem 0;
  }}
  details.glossary summary::-webkit-details-marker {{ display: none; }}
  details.glossary summary::before {{
    content: "▸"; display: inline-block; transition: transform 0.15s; font-size: 0.75rem; color: var(--text-muted);
  }}
  details.glossary[open] summary::before {{ transform: rotate(90deg); }}
  details.glossary .glossary-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.9rem 1.4rem;
    margin: 0.9rem 0 0;
  }}
  details.glossary dt {{ font-weight: 700; color: var(--text-primary); font-size: 0.8rem; margin: 0; }}
  details.glossary dd {{ margin: 0.2rem 0 0; line-height: 1.55; }}
  details.glossary .glossary-warn {{
    margin-top: 1rem; padding: 0.65rem 0.85rem; border-radius: 8px;
    background: var(--warning-wash); color: var(--warning); line-height: 1.55;
  }}

  .th-tip {{ position: relative; display: inline-flex; align-items: center; gap: 0.3rem; cursor: help; }}
  .th-tip .tip-icon {{
    width: 13px; height: 13px; border-radius: 50%; background: var(--border); color: var(--text-muted);
    font-size: 0.63rem; font-style: normal; font-weight: 700; text-transform: none; letter-spacing: normal;
    display: inline-flex; align-items: center; justify-content: center; flex: none;
  }}
  .th-tip .tip-text {{
    visibility: hidden; opacity: 0; position: absolute; top: 135%; right: 0; transform: translateY(-2px);
    background: var(--text-primary); color: var(--page); padding: 0.5rem 0.7rem; border-radius: 8px;
    font-size: 0.72rem; font-weight: 400; text-transform: none; letter-spacing: normal; white-space: normal;
    width: max-content; max-width: 220px; line-height: 1.45; transition: opacity 0.15s, visibility 0.15s;
    z-index: 20; pointer-events: none; box-shadow: 0 6px 20px rgba(0,0,0,0.3);
  }}
  .th-tip:hover .tip-text, .th-tip:focus .tip-text, .th-tip:focus-within .tip-text {{
    visibility: visible; opacity: 1;
  }}

  .bestfor-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 0.9rem; }}
  .bestfor-card {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 1rem 1.1rem; border-left: 3px solid var(--tone, var(--series-1));
    display: flex; flex-direction: column; gap: 0.5rem;
  }}
  .bestfor-card .bf-title {{
    font-size: 0.78rem; font-weight: 700; color: var(--text-primary); line-height: 1.3;
    display: flex; align-items: center; gap: 0.4rem;
  }}
  .bestfor-card .bf-title::before {{
    content: ""; width: 8px; height: 8px; border-radius: 50%; flex: none;
    background: var(--tone, var(--series-1));
  }}
  .bestfor-card .bf-winner {{ font-family: ui-monospace, monospace; font-size: 0.88rem; font-weight: 700; color: var(--text-primary); word-break: break-word; }}
  .bestfor-card .bf-metric {{ font-size: 0.78rem; color: var(--text-muted); font-variant-numeric: tabular-nums; }}
  .bestfor-card .bf-desc {{ font-size: 0.78rem; color: var(--text-secondary); line-height: 1.5; }}

  .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1rem; }}
  .stat-chart-card {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 1rem 1.1rem 0.9rem; border-top: 3px solid var(--tone, var(--series-1));
  }}
  .stat-chart-card .sc-title {{ font-size: 0.82rem; font-weight: 700; color: var(--text-primary); margin: 0 0 0.15rem; }}
  .stat-chart-card .sc-unit {{ font-size: 0.72rem; color: var(--text-muted); margin: 0 0 0.8rem; }}
  .bar-row {{
    display: grid; grid-template-columns: 1.1rem minmax(0, 1fr) auto; grid-template-rows: auto auto;
    align-items: center; column-gap: 0.55rem; padding: 0.28rem 0.3rem; margin: 0 -0.3rem;
    border-radius: 6px; transition: background 0.12s;
  }}
  .bar-row:hover, .bar-row:focus-within {{ background: color-mix(in srgb, var(--tone, var(--series-1)) 10%, transparent); }}
  .bar-row .bar-rank {{
    grid-column: 1; grid-row: 1 / 3; font-size: 0.7rem; font-weight: 700; color: var(--text-muted);
    text-align: right; font-variant-numeric: tabular-nums;
  }}
  .bar-row.rank-1 .bar-rank {{ color: var(--text-primary); font-weight: 800; }}
  .bar-row .bar-label {{
    grid-column: 2; grid-row: 1; font-family: ui-monospace, monospace; font-size: 0.72rem;
    color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    margin-bottom: 0.22rem;
  }}
  .bar-row .bar-track {{
    grid-column: 2; grid-row: 2; height: 12px; border-radius: 4px;
    background: color-mix(in srgb, var(--tone, var(--series-1)) 14%, transparent);
    overflow: hidden; position: relative;
  }}
  .bar-row .bar-fill {{
    display: block; height: 100%; border-radius: 4px 0 0 4px; background: var(--tone, var(--series-1));
    transition: filter 0.12s;
  }}
  .bar-row:hover .bar-fill, .bar-row:focus-within .bar-fill {{ filter: brightness(1.12); }}
  .bar-row .bar-value {{
    grid-column: 3; grid-row: 1 / 3; font-size: 0.76rem; font-weight: 700; font-variant-numeric: tabular-nums;
    color: var(--text-primary); white-space: nowrap; padding-left: 0.2rem;
  }}

  section.card {{
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    border-left: 3px solid var(--accent, var(--series-1));
    padding: 1.4rem 1.5rem 0.6rem; margin-bottom: 1.6rem; scroll-margin-top: 3.5rem;
  }}
  h2 {{
    font-size: 1.05rem; font-weight: 700; margin: 0 0 0.45rem;
    display: flex; align-items: center; gap: 0.5rem;
  }}
  h2::before {{
    content: ""; width: 10px; height: 10px; border-radius: 3px; flex: none;
    background: var(--accent, var(--series-1));
  }}
  .section-note {{ color: var(--text-secondary); font-size: 0.83rem; margin: 0 0 1rem; max-width: 85ch; line-height: 1.55; }}
  .section-note code {{ background: var(--series-1-wash); color: var(--series-1); padding: 0.05rem 0.35rem; border-radius: 4px; font-size: 0.85em; }}

  .cat-badge {{
    display: inline-block; padding: 0.2rem 0.6rem; border-radius: 7px;
    font-size: 0.78rem; font-weight: 700; white-space: nowrap;
    background: color-mix(in srgb, var(--tone) 16%, transparent); color: var(--tone);
  }}
  .cat-1 {{ --tone: var(--cat-1); }} .cat-2 {{ --tone: var(--cat-2); }}
  .cat-3 {{ --tone: var(--cat-3); }} .cat-4 {{ --tone: var(--cat-4); }}
  .cat-5 {{ --tone: var(--cat-5); }} .cat-6 {{ --tone: var(--cat-6); }}
  .cat-7 {{ --tone: var(--cat-7); }} .cat-8 {{ --tone: var(--cat-8); }}

  .table-scroll {{ overflow-x: auto; margin: 0 -0.1rem 1.2rem; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th, td {{ text-align: right; padding: 0.6rem 0.75rem; border-bottom: 1px solid var(--gridline); white-space: nowrap; }}
  th:first-child, td:first-child, th:nth-child(2), td:nth-child(2) {{ text-align: left; white-space: normal; }}
  td.wrap {{ text-align: left; white-space: normal; min-width: 28ch; }}
  th {{
    font-weight: 600; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.03em;
    color: var(--text-muted); border-bottom: 1px solid var(--border);
  }}
  tbody tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover td {{ background: var(--series-1-wash); }}
  td.model {{ font-family: ui-monospace, monospace; font-size: 0.78rem; color: var(--text-primary); }}
  .rank1 td {{ background: var(--series-1-wash); }}
  .rank1 td.model {{ color: var(--series-1); font-weight: 700; }}
  .na {{ color: var(--text-muted); }}
  .score {{ font-variant-numeric: tabular-nums; font-weight: 600; }}

  .pill {{
    display: inline-flex; align-items: center; gap: 0.3rem; padding: 0.15rem 0.55rem;
    border-radius: 999px; font-size: 0.74rem; font-weight: 600; white-space: nowrap;
  }}
  .pill-good {{ background: var(--good-wash); color: var(--good); }}
  .pill-warning {{ background: var(--warning-wash); color: var(--warning); }}
  .pill::before {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }}

  footer {{ margin-top: 1rem; padding-top: 1.2rem; border-top: 1px solid var(--border); font-size: 0.8rem; color: var(--text-muted); }}
  footer a {{ color: var(--series-1); }}
</style>
</head>
<body>
<div class="viz-root">
<div class="wrap">
<header class="hero">
<div class="brand-row">
  <span class="logo-mark">{logo_svg}</span>
  <h1 class="wordmark">dgx_spark_benchy</h1>
</div>
<p class="byline">leaderboard · by the Nokast community</p>
<p class="subtitle">Real numbers from actually running each model on one NVIDIA DGX Spark
(128GB unified memory) — not vendor benchmarks. Every row below sent real requests to a real
server and measured what happened.</p>
<p class="meta">generated from {csv_name} · {n} model(s) benchmarked · sorted by completeness, then score, then most-recently tested</p>
</header>

<nav class="pagenav">
  <a href="#champions" style="--dot: var(--cat-3)">No.1 picks</a>
  <a href="#best-for" style="--dot: var(--cat-1)">Best for...</a>
  <a href="#stats" style="--dot: var(--cat-4)">Top 5 charts</a>
  <a href="#overall" style="--dot: var(--cat-3)">Overall quality</a>
  <a href="#capacity" style="--dot: var(--cat-2)">Concurrency</a>
  <a href="#hermes" style="--dot: var(--cat-7)">Hermes</a>
  <a href="#context-scaling" style="--dot: var(--cat-5)">Context scaling</a>
  <a href="#performance" style="--dot: var(--cat-4)">Performance</a>
  <a href="#telemetry" style="--dot: var(--cat-6)">Telemetry</a>
</nav>

<div class="stat-row">
  <div class="stat-tile">
    <p class="label">Models benchmarked</p>
    <p class="value">{n}</p>
    <p class="sub">on one GB10 box</p>
  </div>
</div>

<div id="champions" style="scroll-margin-top: 3.5rem;">
<div class="champion-grid">
{champion_cards}
</div>
<p class="compare-note">{compare_note}</p>
</div>

<details class="glossary">
<summary>What do Quality / Reliability / Efficiency / Responsiveness actually mean?</summary>
<dl class="glossary-grid">
  <div><dt>LocalScore (Overall table)</dt><dd>One 0-100 number: 45% Quality + 15% Reliability + 20% Efficiency + 20% Responsiveness, all defined below.</dd></div>
  <div><dt>Quality</dt><dd>Mean graded score across the 22-task eval suite (tool use, coding, safety, instructions, and more), repeated 3x per task.</dd></div>
  <div><dt>Reliability</dt><dd>How consistent the score was across those repeats — 100 means zero variance, a lucky/unlucky single run isn't rewarded or punished.</dd></div>
  <div><dt>Efficiency</dt><dd>Average decode speed during the eval run, scored against an 80 tok/s target (100 = at or above target, not "fastest wins everything").</dd></div>
  <div><dt>Responsiveness (Overall table)</dt><dd>Median <b>total</b> reply time (first token through the full answer) across eval trials, scored against a 10-second cap — a model that "thinks" at length before answering is penalized here even if it starts fast.</dd></div>
  <div><dt>Hermes Score</dt><dd>A separate 0-100 number for personal-agent-harness fitness: 50% Quality + 30% Capacity + 20% Responsiveness, defined below — not the same inputs as LocalScore.</dd></div>
  <div><dt>Quality (Hermes table)</dt><dd>Mean score across a different, smaller 7-task hermes-shaped task set (tool chains, web search, remembering things across a conversation) — not the 22-task eval suite above.</dd></div>
  <div><dt>Capacity (Hermes table)</dt><dd>How many concurrent hermes-shaped sessions it handled vs. a 16-session target — can mean "tested this far without breaking," not always a proven hard ceiling.</dd></div>
  <div><dt>Responsiveness (Hermes table)</dt><dd>Baseline time-to-first-token only, at a single user (no concurrent load), scored against a 1.5-second target — deliberately not the same measurement as Overall table's Responsiveness.</dd></div>
</dl>
<p class="glossary-warn">⚠️ <b>Quality</b> and <b>Responsiveness</b> are reused column names with genuinely different definitions in the Overall table vs. the Hermes table — a model can score very differently on each. Hover the ⓘ on any column header below for a quick reminder.</p>
</details>

<section class="card" id="best-for" style="--accent: var(--cat-1)">
<h2>Best model for...</h2>
<p class="section-note">Different from the No.1 picks above on purpose — each card here picks a
winner for one specific thing you might care about, straight from the same raw measurements,
instead of one composite number trying to represent everything at once. A model can win a category
here and rank modestly elsewhere, or vice versa.</p>
<div class="bestfor-grid">
{best_for_cards}
</div>
</section>

<section class="card" id="stats" style="--accent: var(--cat-4)">
<h2>Top 5 by the numbers</h2>
<p class="section-note">A faster-to-scan companion to the detail tables below, not a
replacement — each panel ranks every model with data for that one metric and shows the top 5,
bar length and the number at the tip both carrying the same value. Hover or tab through a bar
for the full model name if it's cut off.</p>
<div class="stats-grid">
{stats_panels}
</div>
</section>

<section class="card" id="overall" style="--accent: var(--cat-3)">
<h2>Overall quality ranking</h2>
<p class="section-note">General-purpose accuracy across 22 graded tasks (tool use, coding, safety,
instruction-following, and more). LocalScore is one 0-100 number combining how often the model got
the task right (Quality), how consistent it was across repeats (Reliability), how good its
accuracy-per-token was (Efficiency), and how fast it started responding (Responsiveness). A
different 0-100 number from Hermes Score below — see that section for what that one means.
<b>Avg tok/s</b> here is a blended average across every decode-speed reading recorded for this
model (short quick tasks and long-context runs together), so it can land well below the model's
best case — that peak number is what <a href="#best-for">Best model for → Fastest</a> and the
<a href="#performance">Decode peak</a> column further down report instead.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>status</th><th>LocalScore</th>
  <th><span class="th-tip" tabindex="0">Quality<span class="tip-icon">i</span><span class="tip-text">Mean graded score across the 22-task eval suite. A different task set from the Hermes table's "Quality" below.</span></span></th>
  <th><span class="th-tip" tabindex="0">Reliability<span class="tip-icon">i</span><span class="tip-text">How consistent the score was across 3 repeats — 100 = zero variance.</span></span></th>
  <th><span class="th-tip" tabindex="0">Efficiency<span class="tip-icon">i</span><span class="tip-text">Average decode speed during the eval run, scored against an 80 tok/s target.</span></span></th>
  <th><span class="th-tip" tabindex="0">Responsiveness<span class="tip-icon">i</span><span class="tip-text">Median TOTAL reply time (first token through the full answer) vs. a 10s cap. Not the same measurement as the Hermes table's "Responsiveness."</span></span></th>
  <th>avg&nbsp;tok/s</th><th>last run</th>
</tr></thead>
<tbody>
{overall_rows}
</tbody>
</table>
</div>
{overall_caveats_html}
</section>

<section class="card" id="capacity" style="--accent: var(--cat-2)">
<h2>How many people can use it at once</h2>
<p class="section-note">The peak number of simultaneous requests of that traffic type this box was
actually tested against — <code>orchestrator</code> is multi-step tool-chain traffic (the shape an
autonomous agent sends), <code>coding_agent</code> is code-generation requests, <code>chat_agent</code>
is casual back-and-forth conversation. All three are swept over the same concurrency levels (1, 2,
4, 8, 16, 32), so the numbers are directly comparable to each other.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>tool-chain agents</th><th>coding agents</th><th>chat sessions</th>
  <th>tool-calling works?</th>
</tr></thead>
<tbody>
{orchestrator_rows}
</tbody>
</table>
</div>
</section>

<section class="card" id="hermes" style="--accent: var(--cat-7)">
<h2>Hermes Benchmark — best model for a personal-agent harness</h2>
<p class="section-note">One 0-100 number for "how good would this model be behind a Hermes-style
personal agent": 50% how well it actually completes real agent tasks (tool use, web search,
remembering things across a conversation), 30% how many concurrent sessions it sustains, 20% how
quickly it starts responding.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>Hermes&nbsp;Score</th>
  <th><span class="th-tip" tabindex="0">Quality<span class="tip-icon">i</span><span class="tip-text">Mean score on a separate 7-task hermes-shaped task set (tool chains, web search, memory). Not the 22-task eval suite in the Overall table.</span></span></th>
  <th><span class="th-tip" tabindex="0">Capacity<span class="tip-icon">i</span><span class="tip-text">Concurrent hermes-shaped sessions handled vs. a 16-session target. Can mean "tested this far without breaking," not always a proven ceiling.</span></span></th>
  <th><span class="th-tip" tabindex="0">Responsiveness<span class="tip-icon">i</span><span class="tip-text">Baseline time-to-first-token only, single user, vs. a 1.5s target. Not the same measurement as the Overall table's "Responsiveness."</span></span></th>
  <th>approx size</th>
</tr></thead>
<tbody>
{hermes_rows}
</tbody>
</table>
</div>
<p class="section-note">{hermes_callout}</p>
</section>

<section class="card" id="context-scaling" style="--accent: var(--cat-5)">
<h2>Context scaling — does speed hold up as documents get longer?</h2>
<p class="section-note">Same-model decode speed at its smallest vs. largest tested context, both
from the same <code>speed</code> sweep run. <b>Stability</b> is
100 × (tok/s at largest context) / (tok/s at smallest context) — 100% means no slowdown at all as
the prompt grows; a low number means the model falls off hard on long documents even though it
might look fine on a short prompt. <b>Peak</b> is the single fastest decode_tps ever recorded for
this model at any context size, no quality filter. <b>reasoning?</b> is derived from whether any
measured reasoning time was ever recorded for this label, not a name guess — note that a
reasoning-capable model's thinking-ON and thinking-OFF entries can have very different stability
curves, so check the label, not just the model name.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>reasoning?</th><th>@ smallest ctx</th><th>@ largest ctx</th>
  <th>stability</th><th>peak (any context)</th>
</tr></thead>
<tbody>
{context_scaling_rows}
</tbody>
</table>
</div>
<p class="section-note">{context_scaling_callout}</p>
</section>

<section class="card" id="performance" style="--accent: var(--cat-4)">
<h2>Detailed inference performance</h2>
<p class="section-note">Best-case single-stream timing at the smallest context tested, the
largest context that actually returned a real answer, and the GPU memory budget each model was
served at. TTFT = time to first token, TPOT = time per output token (decode latency), prefill =
how fast it reads the prompt before answering. <b>Max document size</b> is the actual measured
prompt token count of the largest successful run, not the round number passed to
<code>--contexts</code> — different tokenizers turn the same target size into different real
token counts, so this can land a bit above or below what was requested.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>GPU&nbsp;util&nbsp;used</th><th>Load&nbsp;time</th>
  <th>Max&nbsp;document&nbsp;size</th><th>TTFT&nbsp;(ms)</th>
  <th>Prefill&nbsp;(tok/s)</th><th>Decode&nbsp;peak&nbsp;(tok/s)</th><th>TPOT&nbsp;(ms)</th>
</tr></thead>
<tbody>
{perf_rows}
</tbody>
</table>
</div>
</section>

<section class="card" id="telemetry" style="--accent: var(--cat-6)">
<h2>Machine telemetry</h2>
<p class="section-note">Real GPU behavior sampled every 5s for the duration of each model's
benchmark run (not the box's own hermes-vllm production traffic) — how hot, how loaded, and how
much memory it actually used, versus the --gpu-memory-utilization flag we asked vLLM to target.
Only present for runs after telemetry capture was added; older runs show —.</p>
<div class="table-scroll">
<table>
<thead><tr>
  <th>model</th><th>label</th><th>Peak&nbsp;GPU&nbsp;util</th><th>Avg&nbsp;GPU&nbsp;util</th>
  <th>Peak&nbsp;memory&nbsp;used</th><th>Peak&nbsp;temp</th><th>Peak&nbsp;power</th>
</tr></thead>
<tbody>
{telemetry_rows}
</tbody>
</table>
</div>
</section>

<footer>See the <a href="MODEL_WIKI.md">Model Wiki</a> for which models are officially recommended
for DGX Spark / GB10 and what each one is actually good at, and the repo README for methodology.</footer>
</div>
</div>
</body>
</html>
"""


def _th_tip(label, tip_text):
    """Column header with a hover/focus tooltip -- used on columns whose name (Quality,
    Responsiveness, Capacity) is reused with a different definition elsewhere on the page, so a
    reminder is one hover away instead of requiring a trip back to the glossary."""
    return (
        f'<span class="th-tip" tabindex="0">{html.escape(label)}'
        f'<span class="tip-icon">i</span>'
        f'<span class="tip-text">{html.escape(tip_text)}</span></span>'
    )


def _hfmt(v, digits=1):
    return '<span class="na">—</span>' if v is None else f'<span class="score">{v:.{digits}f}</span>'


def _hfmt_unit(v, unit, digits=0):
    return '<span class="na">—</span>' if v is None else f'<span class="score">{v:.{digits}f}{unit}</span>'


def _rank_entries(entries):
    """Complete runs before partial ones, best score first within each group, most-recently
    tested first as the final tie-break (stable sort applied least-significant key first)."""
    def overall_score(e):
        return e["hermes_hermes_score"] if e["hermes_hermes_score"] is not None else e["localscore"]

    ranked = sorted(entries, key=lambda e: e["timestamp"], reverse=True)
    ranked = sorted(ranked, key=lambda e: (e["status"] != "complete",
                                            overall_score(e) is None,
                                            -(overall_score(e) or 0)))
    return ranked


def _domain_highlight(e):
    """Best-scoring eval domain for this entry, plain-language, or None if no domain data."""
    dq = e.get("domain_quality") or {}
    if not dq:
        return None
    name, val = max(dq.items(), key=lambda kv: kv[1])
    return name.replace("_", " "), val


def _overall_highlights(e):
    bullets = []
    if e.get("quality") is not None:
        bullets.append(f"{e['quality']:.0f}/100 quality across the 22-task graded eval")
    dom = _domain_highlight(e)
    if dom:
        bullets.append(f"Strongest domain: {dom[0]} ({dom[1]:.0f}/100)")
    if e.get("peak_decode_tps") is not None:
        bullets.append(f"{e['peak_decode_tps']:.0f} tok/s peak decode speed")
    if e.get("max_concurrent") is not None:
        bullets.append(f"Handles {e['max_concurrent']} concurrent agent/coding/chat sessions")
    tc = e.get("tier3_pass", {}).get("tool_call")
    if tc == 1.0:
        bullets.append("Tool-calling confirmed working")
    return bullets[:4]


def _hermes_highlights(e):
    bullets = []
    if e.get("hermes_quality") is not None:
        bullets.append(f"{e['hermes_quality']:.0f}/100 on real agent tasks (tools, web search, memory)")
    ceiling = e.get("ceilings", {}).get("hermes")
    if ceiling is not None:
        bullets.append(f"Tested up to {ceiling} concurrent Hermes-shaped agent sessions without breaking")
    if (e.get("hermes_responsiveness_norm") or 0) >= 70:
        bullets.append("Starts responding quickly (low TTFT)")
    if e.get("size_b") is not None:
        bullets.append(f"~{e['size_b']:.0f}B parameters")
    return bullets[:4]


def _champion_card(kicker_medal, kicker_label, accent_var, e, score, score_label, bullets):
    if e is None:
        return (
            f'<div class="champion-card" style="--accent: var({accent_var})">'
            f'<p class="kicker"><span class="medal">{kicker_medal}</span> {html.escape(kicker_label)}</p>'
            f'<p class="champ-model"><span class="na">no qualifying runs yet</span></p>'
            f'</div>'
        )
    bullets_html = "".join(f"<li>{html.escape(b)}</li>" for b in bullets) or (
        '<li style="padding-left:0"><span class="na">no supporting detail recorded</span></li>')
    return (
        f'<div class="champion-card" style="--accent: var({accent_var})">'
        f'<p class="kicker"><span class="medal">{kicker_medal}</span> {html.escape(kicker_label)}</p>'
        f'<p class="champ-model">{html.escape((e["model"] or e["label"]) + _reasoning_tag(e))}</p>'
        f'<div class="champ-score-row"><span class="champ-score">{score}</span>'
        f'<span class="champ-score-label">{html.escape(score_label)}</span></div>'
        f'<ul class="why-list">{bullets_html}</ul>'
        f'</div>'
    )


def _render_stat_panel(cat_i, title, subtitle, entries, value_fn, fmt_fn, unit):
    """One 'top 5 by metric' bar-chart panel -- horizontal bars (model names run long, so a
    ranked vertical list of horizontal bars reads better than columns), one flat accent hue per
    panel since all 5 bars are the same metric (length already carries the magnitude -- no
    second color dimension needed), direct value label at every bar's tip since there are only
    5 of them per panel (selective labeling, not a number-on-every-point chart)."""
    slot = (cat_i % len(CAT_COLORS)) + 1
    scored = sorted(
        ((e, value_fn(e)) for e in entries if value_fn(e) is not None),
        key=lambda pair: pair[1], reverse=True,
    )[:5]
    if not scored:
        rows_html = '<p class="section-note" style="margin:0"><span class="na">no data yet</span></p>'
    else:
        max_v = scored[0][1] or 1
        rows = []
        for i, (e, v) in enumerate(scored):
            pct = max(2, round((v / max_v) * 100)) if max_v else 2
            name = (e["model"] or e["label"]) + _reasoning_tag(e)
            rows.append(
                f'<div class="bar-row{" rank-1" if i == 0 else ""}" tabindex="0">'
                f'<span class="bar-rank">{i + 1}</span>'
                f'<span class="bar-label" title="{html.escape(name)}">{html.escape(name)}</span>'
                f'<span class="bar-track"><span class="bar-fill" style="width:{pct}%"></span></span>'
                f'<span class="bar-value">{fmt_fn(v)}{html.escape(unit)}</span>'
                f'</div>'
            )
        rows_html = "\n".join(rows)
    return (
        f'<div class="stat-chart-card" style="--tone: var(--cat-{slot})">'
        f'<p class="sc-title">{html.escape(title)}</p>'
        f'<p class="sc-unit">{html.escape(subtitle)}</p>'
        f'{rows_html}'
        f'</div>'
    )


def render_html(entries, csv_name):
    ranked = _rank_entries(entries)

    best_for_cards = []
    for cat_i, (title, desc, eligible, sort_key, metric_key, fmt_str) in enumerate(CATEGORIES):
        winner = best_for_category(entries, (title, desc, eligible, sort_key, metric_key, fmt_str))
        slot = (cat_i % len(CAT_COLORS)) + 1
        if not winner:
            best_for_cards.append(
                f'<div class="bestfor-card" style="--tone: var(--cat-{slot})">'
                f'<p class="bf-title">{html.escape(title)}</p>'
                f'<p class="bf-winner"><span class="na">no qualifying model yet</span></p>'
                f'<p class="bf-desc">{html.escape(desc)}</p></div>'
            )
            continue
        size = f"{winner['size_b']:.0f}B" if winner.get("size_b") else "—"
        metric_val = fmt_str.format(sort_key(winner))
        best_for_cards.append(
            f'<div class="bestfor-card" style="--tone: var(--cat-{slot})">'
            f'<p class="bf-title">{html.escape(title)}</p>'
            f'<p class="bf-winner">{html.escape(winner["model"] + _reasoning_tag(winner))}</p>'
            f'<p class="bf-metric">{html.escape(metric_val)} · {size}</p>'
            f'<p class="bf-desc">{html.escape(desc)}</p></div>'
        )

    stats_panels = "\n".join(
        _render_stat_panel(i, title, subtitle, entries, value_fn, fmt_fn, unit)
        for i, (title, subtitle, value_fn, fmt_fn, unit) in enumerate(STATS_CHARTS)
    )

    overall_rows = []
    overall_caveats = []
    overall_ranked = sorted(entries, key=lambda e: (e["localscore"] is None, -(e["localscore"] or 0)))
    for i, e in enumerate(overall_ranked):
        row_cls = ' class="rank1"' if i == 0 and e["status"] == "complete" else ""
        status_s = ('<span class="pill pill-good">complete</span>' if e["status"] == "complete"
                    else '<span class="pill pill-warning">partial</span>')
        star = ""
        cav = caveat_for(e["label"])
        if cav:
            star = ('<span class="th-tip" tabindex="0">*<span class="tip-icon"></span>'
                     f'<span class="tip-text">{html.escape(KNOWN_CAVEATS[cav])}</span></span>')
            if cav not in overall_caveats:
                overall_caveats.append(cav)
        overall_rows.append(
            f"<tr{row_cls}>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}{star}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{status_s}</td>"
            f"<td>{_hfmt(e['localscore'])}</td>"
            f"<td>{_hfmt(e['quality'])}</td>"
            f"<td>{_hfmt(e['reliability'])}</td>"
            f"<td>{_hfmt(e['efficiency'])}</td>"
            f"<td>{_hfmt(e['responsiveness'])}</td>"
            f"<td>{_hfmt(e['decode_tps'])}</td>"
            f"<td>{html.escape(e['timestamp'][:10])}</td>"
            f"</tr>"
        )

    overall_caveats_html = ""
    if overall_caveats:
        items = "".join(f"<li>* {html.escape(KNOWN_CAVEATS[lbl])}</li>" for lbl in overall_caveats)
        overall_caveats_html = f'<ul class="section-note" style="margin-top:0.5em">{items}</ul>'

    orchestrator_rows = []
    orch_ranked = sorted(entries, key=lambda e: -(e["ceilings"].get("orchestrator") or -1))
    for e in orch_ranked:
        c = e["ceilings"]
        tc = e["tier3_pass"].get("tool_call")
        tc_s = "✅" if tc == 1.0 else ("❌" if tc == 0.0 else '<span class="na">—</span>')
        orchestrator_rows.append(
            f"<tr>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{c.get('orchestrator') or '<span class=\"na\">—</span>'}</td>"
            f"<td>{c.get('coding_agent') or '<span class=\"na\">—</span>'}</td>"
            f"<td>{c.get('chat_agent') or '<span class=\"na\">—</span>'}</td>"
            f"<td>{tc_s}</td>"
            f"</tr>"
        )

    hermes_entries = [e for e in entries if e.get("hermes_hermes_score") is not None]
    hermes_rows = []
    hermes_ranked = sorted(hermes_entries, key=lambda e: -(e["hermes_hermes_score"] or 0))
    for e in hermes_ranked:
        size = f"{e['size_b']:.0f}B" if e.get("size_b") else '<span class="na">—</span>'
        hermes_rows.append(
            f"<tr>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{_hfmt(e['hermes_hermes_score'])}</td>"
            f"<td>{_hfmt(e['hermes_quality'])}</td>"
            f"<td>{_hfmt(e['hermes_capacity_norm'])}</td>"
            f"<td>{_hfmt(e['hermes_responsiveness_norm'])}</td>"
            f"<td>{size}</td>"
            f"</tr>"
        )
    if not hermes_rows:
        hermes_callout = "No <code>hermes</code> benchmark runs recorded yet."
    else:
        passing = [e for e in hermes_entries if (e["hermes_hermes_score"] or 0) >= 70 and e.get("size_b")]
        if passing:
            smallest = min(passing, key=lambda e: e["size_b"])
            largest = max(passing, key=lambda e: e["size_b"])
            hermes_callout = (
                f"<b>Smallest model that's actually good enough (70+/100):</b> "
                f"{html.escape(smallest['model'] + _reasoning_tag(smallest))} (~{smallest['size_b']:.0f}B, score "
                f"{smallest['hermes_hermes_score']:.1f}) — the one to reach for if you're tight on "
                f"memory. <b>Largest model tested:</b> {html.escape(largest['model'] + _reasoning_tag(largest))} "
                f"(~{largest['size_b']:.0f}B, score {largest['hermes_hermes_score']:.1f}) — the "
                f"highest-quality option this box can run."
            )
        else:
            hermes_callout = ""

    scaling_entries = [e for e in entries if e.get("ctx_stability_pct") is not None]
    context_scaling_rows = []
    scaling_ranked = sorted(scaling_entries, key=lambda e: -(e["ctx_stability_pct"] or 0))
    for e in scaling_ranked:
        series = e["context_scaling"]
        lo_ctx, lo_tps = series[0]
        hi_ctx, hi_tps = series[-1]
        r_tag = "🧠 yes" if e["is_reasoning_observed"] else "no"
        context_scaling_rows.append(
            f"<tr>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{r_tag}</td>"
            f"<td>{lo_tps:.0f} tok/s @{html.escape(_fmt_context(lo_ctx))}</td>"
            f"<td>{hi_tps:.0f} tok/s @{html.escape(_fmt_context(hi_ctx))}</td>"
            f"<td>{e['ctx_stability_pct']:.0f}%</td>"
            f"<td>{_hfmt(e.get('peak_decode_tps'), 0)}</td>"
            f"</tr>"
        )
    if not context_scaling_rows:
        context_scaling_callout = "No models with multi-context <code>speed</code> sweeps recorded yet."
    else:
        reasoning_group = [e["ctx_stability_pct"] for e in scaling_entries if e["is_reasoning_observed"]]
        nonreasoning_group = [e["ctx_stability_pct"] for e in scaling_entries if not e["is_reasoning_observed"]]
        most_stable = max(scaling_entries, key=lambda e: e["ctx_stability_pct"])
        fastest_peak = max((e for e in entries if e.get("peak_decode_tps")),
                            key=lambda e: e["peak_decode_tps"], default=None)
        parts = []
        if reasoning_group and nonreasoning_group:
            r_avg = sum(reasoning_group) / len(reasoning_group)
            nr_avg = sum(nonreasoning_group) / len(nonreasoning_group)
            parts.append(
                f"<b>Reasoning models average stability: {r_avg:.0f}%</b> (n={len(reasoning_group)}) "
                f"vs. <b>non-reasoning: {nr_avg:.0f}%</b> (n={len(nonreasoning_group)})."
            )
        parts.append(
            f"<b>Most stable at long context:</b> {html.escape(most_stable['model'])} "
            f"({html.escape(most_stable['label'])}) ({most_stable['ctx_stability_pct']:.0f}%)."
        )
        if fastest_peak:
            parts.append(
                f"<b>Fastest single-context peak (no quality filter):</b> "
                f"{html.escape(fastest_peak['model'])} ({html.escape(fastest_peak['label'])}) "
                f"({fastest_peak['peak_decode_tps']:.0f} tok/s)."
            )
        context_scaling_callout = " ".join(parts)

    perf_rows = []
    for e in ranked:
        gpu_util_s = f"{e['gpu_util']:.2f}" if e.get("gpu_util") is not None else '<span class="na">—</span>'
        perf_rows.append(
            f"<tr>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{gpu_util_s}</td>"
            f"<td>{_hfmt_unit(e.get('load_time_s'), 's')}</td>"
            f"<td>{html.escape(_fmt_context(e.get('max_context_ok')))}</td>"
            f"<td>{_hfmt(e['ttft_ms'], 0)}</td>"
            f"<td>{_hfmt(e['peak_prefill_tps'], 0)}</td>"
            f"<td>{_hfmt(e['peak_decode_tps'], 0)}</td>"
            f"<td>{_hfmt(e['tpot_ms'], 0)}</td>"
            f"</tr>"
        )

    telemetry_rows = []
    for e in ranked:
        mem_s = (f"{e['peak_mem_used_gb']:.0f}GB ({e['peak_mem_pct']:.0f}%)"
                 if e.get("peak_mem_used_gb") is not None else None)
        telemetry_rows.append(
            f"<tr>"
            f"<td class=\"model\">{html.escape(e['model'] or '—')}</td>"
            f"<td>{html.escape(e['label'])}</td>"
            f"<td>{_hfmt_unit(e.get('peak_gpu_util_pct'), '%')}</td>"
            f"<td>{_hfmt_unit(e.get('avg_gpu_util_pct'), '%')}</td>"
            f"<td>{html.escape(mem_s) if mem_s else '<span class=\"na\">—</span>'}</td>"
            f"<td>{_hfmt_unit(e.get('peak_temp_c'), '°C')}</td>"
            f"<td>{_hfmt_unit(e.get('peak_power_w'), 'W')}</td>"
            f"</tr>"
        )

    top_local = overall_ranked[0] if overall_ranked and overall_ranked[0].get("localscore") is not None else None
    top_hermes = hermes_ranked[0] if hermes_ranked else None

    champion_cards = "\n".join([
        _champion_card("🏆", "No.1 overall quality (LocalScore)", "--cat-3", top_local,
                        fmt(top_local["localscore"]) if top_local else "—", "/ 100",
                        _overall_highlights(top_local) if top_local else []),
        _champion_card("🤖", "No.1 for a personal-agent harness (Hermes Score)", "--cat-7", top_hermes,
                        fmt(top_hermes["hermes_hermes_score"]) if top_hermes else "—", "/ 100",
                        _hermes_highlights(top_hermes) if top_hermes else []),
    ])

    if not top_local and not top_hermes:
        compare_note = "Run a benchmark to see the No.1 picks here."
    elif top_local and top_hermes and top_local["label"] == top_hermes["label"]:
        compare_note = (
            f'<b>{html.escape(top_local["model"] + _reasoning_tag(top_local))}</b> leads both benchmarks outright right now — '
            f'the standout pick on this box whether you care about general-purpose accuracy or '
            f'agent-harness fitness.'
        )
    elif top_local and top_hermes:
        compare_note = (
            f'<b>Which one should you use?</b> For the most broadly accurate model on general '
            f'tasks (coding, instructions, safety, long documents), go with '
            f'<b>{html.escape(top_local["model"] + _reasoning_tag(top_local))}</b>. For a personal-agent harness specifically '
            f'— tool calls, memory across turns, serving many concurrent sessions — '
            f'<b>{html.escape(top_hermes["model"] + _reasoning_tag(top_hermes))}</b> is the stronger pick; see the Hermes '
            f'Benchmark section below for why.'
        )
    else:
        winner = top_local or top_hermes
        compare_note = (
            f'<b>{html.escape(winner["model"])}</b> is the only model with a complete score so far '
            f'— run more benchmarks to get a real comparison.'
        )

    return HTML_TEMPLATE.format(
        logo_svg=_load_logo_inline(),
        csv_name=html.escape(csv_name), n=len(entries),
        champion_cards=champion_cards, compare_note=compare_note,
        best_for_cards="\n".join(best_for_cards), stats_panels=stats_panels,
        overall_rows="\n".join(overall_rows), overall_caveats_html=overall_caveats_html,
        orchestrator_rows="\n".join(orchestrator_rows),
        hermes_rows="\n".join(hermes_rows) if hermes_rows else
            '<tr><td colspan="7"><span class="na">no hermes benchmark runs recorded yet</span></td></tr>',
        hermes_callout=hermes_callout,
        context_scaling_rows="\n".join(context_scaling_rows) if context_scaling_rows else
            '<tr><td colspan="7"><span class="na">no multi-context speed sweeps recorded yet</span></td></tr>',
        context_scaling_callout=context_scaling_callout,
        perf_rows="\n".join(perf_rows), telemetry_rows="\n".join(telemetry_rows))


def main():
    ap = argparse.ArgumentParser(description="Build a markdown + HTML leaderboard from spark_bench_plus results")
    ap.add_argument("--csv", default=DEFAULT_CSV)
    ap.add_argument("--out", default=DEFAULT_OUT, help="markdown output path")
    ap.add_argument("--html", default=DEFAULT_HTML_OUT, help="HTML output path")
    ap.add_argument("--write", action="store_true", help="write both --out and --html")
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        print(f"no results yet at {args.csv} — run a benchmark first (see quickbench.sh).")
        return

    rows = load_rows(args.csv)
    entries = build_entries(rows)
    if not entries:
        print("no labeled runs found in CSV.")
        return
    entries = dedup_by_base_model(entries)

    csv_name = os.path.relpath(args.csv, HERE)
    text = "\n".join([
        "# dgx_spark_benchy leaderboard\n",
        f"_generated from `{csv_name}`, {len(entries)} labeled run(s)_\n",
        render_champions(entries),
        render_best_for(entries),
        render_overall(entries),
        render_orchestrator(entries),
        render_hermes(entries),
        render_context_scaling(entries),
    ])
    print(text)

    if args.write:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w") as f:
            f.write(text)
        print(f"\n-> wrote {args.out}")

        os.makedirs(os.path.dirname(args.html), exist_ok=True)
        with open(args.html, "w") as f:
            f.write(render_html(entries, csv_name))
        print(f"-> wrote {args.html}")


if __name__ == "__main__":
    main()
