#!/usr/bin/env python3
"""
spark_bench_plus.py — DGX Spark benchmark harness.

Covers the same ground as github.com/Weschera/spark-bench, plus a capacity
dimension it doesn't have. Same design principles: stdlib only, one
OpenAI-compatible streaming client, long-format CSV output, comparable
across runs.

  interconnect  RoCE bandwidth between nodes (ib_write_bw/ib_read_bw) — only relevant if you're
            running a multi-node Spark cluster; skips cleanly on a single box. (alias: tier1)
  speed     raw inference: TTFT, decode tok/s, TPOT, prefill tok/s across
            context sizes, throughput under concurrency. (alias: tier2)
  checks    real single-shot workload checks: coding (exec-verified), tool call,
            long-context needle retrieval. (alias: tier3)
  eval      graded scenario suite (tool_use, structured, robustness,
            safety, restraint, multi_step, long_context) with partial
            credit + trial statistics (Pass@1, Pass@K, reliability gap)
  capacity  <- the twist. Not "how fast is one request" but "how many
            concurrent AGENT SESSIONS can this box sustain, at a given
            vLLM --gpu-memory-utilization, before accuracy or latency
            falls over" — using pluggable workload profiles (see
            agent_profiles.py) so it fits whatever harness you actually
            run: Hermes, OpenClaw, a custom LangGraph loop, anything.

Requirements: Python 3.10+, stdlib only. Any OpenAI-compatible endpoint
(vLLM, llama.cpp, OpenRouter, etc).

Examples:
  # raw inference speed
  ./spark_bench_plus.py speed --label qwen-baseline \\
      --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \\
      --contexts 4096,32768 --concurrency 1,4,16

  ./spark_bench_plus.py eval --label qwen-eval \\
      --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \\
      --repeats 3

  # the twist: capacity at a given gpu_util, auto-restarting vLLM per level
  ./spark_bench_plus.py capacity --label qwen-capacity \\
      --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \\
      --vllm-cmd "vllm serve {model} --gpu-memory-utilization {gpu_util} --port {port}" \\
      --gpu-utils 0.6,0.75,0.85,0.95 \\
      --profiles orchestrator,coding_agent,chat_agent \\
      --concurrency 1,2,4,8,16,32

  # vLLM already running at a fixed gpu_util, just profile your own harness's
  # real prompts (edit hermes_tasks.json to match what your harness sends)
  ./spark_bench_plus.py capacity --label hermes-live \\
      --model nvidia/Qwen3.6-35B-A3B-NVFP4 --endpoint http://localhost:8000/v1 \\
      --gpu-utils 0.85 --skip-restart \\
      --profiles my_hermes_profile --profiles-file hermes_tasks.json \\
      --concurrency 1,2,4,8,16,32,48
"""

import argparse, csv, json, os, re, statistics, subprocess, sys, time
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

import eval_scenarios as ev
import agent_profiles as ap

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "results")
CSV_FIELDS = ["run_id", "timestamp", "cmd", "model", "label", "endpoint",
              "gpu_util", "profile_or_workload", "concurrency", "context",
              "metric", "value", "unit", "notes"]

# --------------------------------------------------------------------------- #
# Run context / CSV + markdown output (same shape as spark-bench)
# --------------------------------------------------------------------------- #

@dataclass
class Ctx:
    label: str
    cmd: str
    model: str = ""
    endpoint: str = ""
    out_dir: str = DEFAULT_OUT
    run_id: str = ""
    rows: list = field(default_factory=list)
    md: list = field(default_factory=list)

    def __post_init__(self):
        if not self.run_id:
            self.run_id = f"{self.label}-{time.strftime('%Y%m%d-%H%M%S')}"
        os.makedirs(os.path.join(self.out_dir, "runs"), exist_ok=True)

    def add(self, gpu_util, profile_or_workload, concurrency, metric, value, unit,
             *, context="", notes=""):
        row = {"run_id": self.run_id, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "cmd": self.cmd, "model": self.model, "label": self.label,
               "endpoint": self.endpoint, "gpu_util": gpu_util,
               "profile_or_workload": profile_or_workload, "concurrency": concurrency,
               "context": context, "metric": metric, "value": value, "unit": unit,
               "notes": notes}
        self.rows.append(row)
        v = f"{value:.2f}" if isinstance(value, float) else value
        print(f"  [{profile_or_workload:<16}] {metric:<20} = {v} {unit}" + (f" ({notes})" if notes else ""))

    def mdln(self, line=""):
        self.md.append(line)

    def flush(self):
        os.makedirs(self.out_dir, exist_ok=True)
        csv_path = os.path.join(self.out_dir, "spark_bench_plus.csv")
        new = not os.path.exists(csv_path)
        with open(csv_path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            if new:
                w.writeheader()
            for r in self.rows:
                w.writerow(r)
        md_path = os.path.join(self.out_dir, "runs", f"{self.run_id}.md")
        with open(md_path, "w") as f:
            f.write("\n".join(self.md) + "\n")
        print(f"\n-> appended {len(self.rows)} rows to {csv_path}")
        print(f"-> wrote summary {md_path}")
        return csv_path, md_path

# --------------------------------------------------------------------------- #
# OpenAI-compatible streaming client
# --------------------------------------------------------------------------- #

def chat_stream(endpoint, model, messages, max_tokens, *, temperature=0.3, tools=None, timeout=300,
                 enable_thinking=True):
    body = {"model": model, "messages": messages, "temperature": temperature,
            "max_tokens": max_tokens, "stream": True,
            "stream_options": {"include_usage": True}}
    if tools:
        body["tools"] = tools
        body["tool_choice"] = "auto"
    if not enable_thinking:
        # vLLM's Qwen3-family chat template reads this to skip the hidden reasoning pass
        # entirely -- confirmed via the model's own docs ("Thinking mode is on by default and
        # can be disabled per request"). Only meaningful for reasoning-capable models; harmless
        # no-op passthrough field for anything else.
        body["chat_template_kwargs"] = {"enable_thinking": False}
        if "inkling" in model.lower():
            # Inkling's template ignores enable_thinking; it reads reasoning_effort ("none" -> 0.0).
            # Its model card notes the minimum still doesn't fully disable reasoning.
            body["chat_template_kwargs"] = {"reasoning_effort": "none"}
    url = endpoint.rstrip("/") + "/chat/completions"
    key = os.environ.get("SPARK_BENCH_API_KEY") or os.environ.get("OPENAI_API_KEY") or "none"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json",
                                           "Authorization": f"Bearer {key}"})
    t0 = time.perf_counter()
    ttft = None          # time to first CONTENT/tool_call token (unchanged meaning -- kept for
                          # every existing formula that reads it, e.g. Responsiveness)
    t_first_any = None   # time to first token of ANY kind (reasoning or content/tool_call) --
                          # the true prefill+queue boundary. Confirmed directly against vLLM's
                          # own protocol source (chat_completion/protocol.py) that its UsageInfo
                          # has no completion_tokens_details.reasoning_tokens breakdown, so a
                          # reasoning/decode split has to be measured client-side from the
                          # stream, not read off a server-provided field.
    text_parts, tool_frags, reasoning_parts = [], [], []
    usage = {}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line or not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except json.JSONDecodeError:
                    continue
                if obj.get("usage"):
                    usage = obj["usage"]
                for ch in obj.get("choices", []):
                    delta = ch.get("delta", {})
                    # vLLM's protocol renames the deprecated "reasoning_content" delta field to
                    # "reasoning" (confirmed in chat_completion/protocol.py) -- check both so
                    # this doesn't silently capture nothing against an older server build.
                    reasoning_piece = delta.get("reasoning") or delta.get("reasoning_content")
                    if reasoning_piece:
                        if t_first_any is None:
                            t_first_any = time.perf_counter() - t0
                        reasoning_parts.append(reasoning_piece)
                    if delta.get("content"):
                        now = time.perf_counter() - t0
                        if t_first_any is None:
                            t_first_any = now
                        if ttft is None:
                            ttft = now
                        text_parts.append(delta["content"])
                    if delta.get("tool_calls"):
                        now = time.perf_counter() - t0
                        if t_first_any is None:
                            t_first_any = now
                        if ttft is None:
                            ttft = now
                        tool_frags.extend(delta["tool_calls"])
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
        return {"error": str(e)[:100], "ttft": None, "total": time.perf_counter() - t0,
                "text": "", "tool_calls": [], "prompt_tokens": 0, "completion_tokens": 0,
                "decode_tps": 0.0, "tpot_ms": 0.0,
                "prefill_ms": None, "reasoning_ms": None, "reasoning_chars": 0, "prefill_tps": 0.0}
    total = time.perf_counter() - t0
    text = "".join(text_parts)
    # RedHatAI/Muse-Glimmer-30B-NVFP4's custom "Onyx ATEM" chat template has no vLLM-compatible
    # reasoning-parser (confirmed 2026-08-16: proprietary tool-call format, no matching vLLM
    # plugin exists for this template family) -- its hidden reasoning is literal text ending in a
    # fixed "assistant to=user" marker before the real answer, all landing in this content channel
    # instead of being split server-side the way every other reasoning model here gets split.
    # Stripped client-side (harness-side, not a vLLM change) so grading sees only the intended
    # final answer, not raw self-talk. Safe as a blanket rule regardless of model: no other
    # model's real content is expected to contain this exact literal marker. Doesn't help
    # tool-call grading -- this model's tool calls are also raw text (<atem:function_calls>...),
    # never routed to the `tool_calls` delta field, so they still won't parse as real tool calls.
    if "assistant to=user" in text:
        text = text.split("assistant to=user", 1)[-1]
    comp = usage.get("completion_tokens") or max(1, len(text) // 4)
    ptoks = usage.get("prompt_tokens")
    # Reasoning models often withhold ALL visible content until thinking finishes, so TTFT can
    # land within a few ms of total — computing tok/s over that near-zero window explodes to
    # nonsense (millions/billions of tok/s). Below a sane floor, fall back to whole-response
    # tok/s instead of pretending the post-TTFT window is a meaningful decode measurement.
    decode_window = total - (ttft or total)
    # decode_tps and tpot_ms should be exact reciprocals of each other (TPOT is documented as
    # "the inverse of decode speed") -- both now divide by max(comp-1, 1): the first output
    # token was already accounted for at TTFT, so only the remaining (comp-1) tokens actually
    # arrived during decode_window/total.
    if decode_window < 0.25:
        tpot_ms = (total / max(comp - 1, 1)) * 1000 if comp > 1 else 0.0
        decode_tps = max(comp - 1, 1) / total if total > 0 else 0.0
    else:
        tpot_ms = (decode_window / max(comp - 1, 1)) * 1000 if comp > 1 else 0.0
        decode_tps = max(comp - 1, 1) / decode_window if comp else 0.0
    reasoning_text = "".join(reasoning_parts)
    # prefill_ms: time to the FIRST token of any kind -- the real prefill+queue latency, not
    # inflated by however long a hidden reasoning pass runs afterward. reasoning_ms: time spent
    # generating hidden reasoning specifically, isolated from both prefill and the final-answer
    # decode phase. Confirmed directly this session that TTFT (first CONTENT token) was being
    # read as if it were prefill time -- for a reasoning model it's actually
    # prefill + entire hidden thinking pass bundled together, which is why "prefill_tps" numbers
    # computed from it looked artificially slow. These three numbers should now sum cleanly:
    # prefill_ms + reasoning_ms + (post-ttft decode) ~= total.
    prefill_ms = round((t_first_any if t_first_any is not None else total) * 1000, 1)
    reasoning_ms = (round((ttft - t_first_any) * 1000, 1)
                     if reasoning_text and ttft is not None and t_first_any is not None else 0.0)
    # Centralized here (not left to each caller to compute) so every command -- eval, capacity,
    # hermes, checks, speed -- reports prefill throughput the same way. This is the number that
    # actually answers "does this task type suit GB10": a short chat/tool-call prompt is
    # decode_tps-dominated (GB10's unified-memory/cache strength), a large-context task is
    # prefill_tps-dominated (the phase that's comparatively weak here) -- comparing the two
    # per task type is the point, not either number alone.
    prefill_tps = (ptoks / (prefill_ms / 1000.0)) if ptoks and prefill_ms else 0.0
    return {"error": None, "ttft": ttft if ttft is not None else total, "total": total,
            "text": text, "tool_calls": _merge_tool_calls(tool_frags),
            "prompt_tokens": ptoks, "completion_tokens": comp,
            "decode_tps": decode_tps, "tpot_ms": tpot_ms,
            "prefill_ms": prefill_ms, "reasoning_ms": reasoning_ms,
            "reasoning_chars": len(reasoning_text), "prefill_tps": round(prefill_tps, 2)}

def _merge_tool_calls(fragments):
    by_idx = {}
    for f in fragments:
        i = f.get("index", 0)
        d = by_idx.setdefault(i, {"function": {"name": "", "arguments": ""}})
        fn = f.get("function", {})
        if fn.get("name"):
            d["function"]["name"] += fn["name"]
        if fn.get("arguments"):
            d["function"]["arguments"] += fn["arguments"]
    return list(by_idx.values())

def _pct(vals, p):
    if not vals:
        return 0.0
    s = sorted(vals)
    k = max(0, min(len(s) - 1, int(round((p / 100) * (len(s) - 1)))))
    return s[k]

# --------------------------------------------------------------------------- #
# Tier 1 : interconnect (multi-node Spark clusters only)
# --------------------------------------------------------------------------- #

def _which(b):
    from shutil import which
    return which(b) is not None

def run_tier1(ctx, args):
    ctx.mdln(f"# Tier 1 — Interconnect ({ctx.run_id})\n")
    if not _which("ib_write_bw"):
        ctx.add("na", "interconnect", "na", "ib_write_bw", "MISSING", "",
                 notes="apt install perftest; single-node Spark boxes can skip tier1")
        ctx.mdln("> `ib_write_bw` not found — install `perftest`, or skip tier1 entirely if this "
                  "is a single Spark box with no RoCE fabric.\n")
        return
    ctx.mdln(f"- peer: `{args.peer_ssh}` links: `{args.links}`\n")
    ctx.mdln("| link | test | BW peak (Gb/s) |")
    ctx.mdln("|------|------|---------------:|")
    for spec in args.links.split(","):
        spec = spec.strip()
        if not spec:
            continue
        dev, peer_ip = spec.split(":")
        cmd = ["ib_write_bw", "-d", dev, "-F", "--report_gbits", peer_ip]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout
            bw = 0.0
            for ln in out.splitlines():
                m = re.match(r"\s*\d+\s+\d+\s+([\d.]+)", ln)
                if m:
                    bw = max(bw, float(m.group(1)))
            ctx.add("na", dev, "na", "ib_write_bw", round(bw, 1), "Gb/s")
            ctx.mdln(f"| `{dev}` | ib_write_bw | {bw:.1f} |")
        except Exception as e:
            ctx.add("na", dev, "na", "ib_write_bw", "FAILED", "", notes=str(e)[:60])
            ctx.mdln(f"| `{dev}` | ib_write_bw | FAILED |")
    ctx.mdln()

# --------------------------------------------------------------------------- #
# Tier 2 : inference
# --------------------------------------------------------------------------- #

FILLER = ("The DGX Spark is a compact AI workstation built around the GB10 "
          "Grace-Blackwell superchip with unified LPDDR5X memory. ")

def _make_prompt(approx_tokens):
    target_chars = int(approx_tokens * 4)
    reps = max(1, target_chars // len(FILLER))
    return FILLER * reps

def run_tier2(ctx, args):
    ctx.mdln(f"# Tier 2 — Inference ({ctx.run_id})\n")
    ctx.mdln(f"- model `{ctx.model}` @ `{ctx.endpoint}`\n")
    ctx.mdln("## Single-stream decode\n")
    ctx.mdln("| context | TTFT (ms) | prefill (ms) | reasoning (ms) | decode tok/s | TPOT (ms) | prefill tok/s | out toks |")
    ctx.mdln("|--------:|----------:|--------------:|----------------:|-------------:|----------:|--------------:|---------:|")
    for cxt in [int(c) for c in args.contexts.split(",") if c.strip()]:
        prompt = _make_prompt(cxt) + ("\n\nWrite a ~400 word essay on how speculative decoding "
                                       "accelerates LLM inference.")
        r = chat_stream(ctx.endpoint, ctx.model, [{"role": "user", "content": prompt}],
                         args.gen_tokens, timeout=args.timeout, enable_thinking=not args.no_think)
        if r["error"]:
            ctx.add("na", "single_stream", "na", "error", r["error"], "", context=cxt)
            ctx.mdln(f"| {cxt} | ERR | - | - | - | - | - | - |")
            continue
        ptoks = r["prompt_tokens"] or cxt
        # prefill_tps now uses prefill_ms (time to first token of ANY kind), not ttft (time to
        # first CONTENT token) -- for a reasoning model those used to be silently the same
        # measurement, meaning "prefill speed" was actually "prefill + hidden reasoning speed,"
        # reading far slower than the model's real prompt-processing throughput.
        prefill_s = (r["prefill_ms"] or 0) / 1000.0
        prefill_tps = ptoks / prefill_s if prefill_s else 0.0
        ctx.add("na", "single_stream", "na", "ttft_ms", round(r["ttft"] * 1000, 1), "ms", context=ptoks)
        ctx.add("na", "single_stream", "na", "prefill_ms", round(r["prefill_ms"] or 0, 1), "ms", context=ptoks)
        if r["reasoning_ms"]:
            ctx.add("na", "single_stream", "na", "reasoning_ms", round(r["reasoning_ms"], 1), "ms", context=ptoks)
            ctx.add("na", "single_stream", "na", "reasoning_chars", r["reasoning_chars"], "chars", context=ptoks)
        ctx.add("na", "single_stream", "na", "decode_tps", round(r["decode_tps"], 2), "tok/s", context=ptoks)
        ctx.add("na", "single_stream", "na", "tpot_ms", round(r["tpot_ms"], 2), "ms", context=ptoks)
        ctx.add("na", "single_stream", "na", "prefill_tps", round(prefill_tps, 2), "tok/s", context=ptoks)
        ctx.mdln(f"| {ptoks} | {r['ttft']*1000:.0f} | {r['prefill_ms'] or 0:.0f} | "
                  f"{r['reasoning_ms'] or 0:.0f} | {r['decode_tps']:.1f} | {r['tpot_ms']:.1f} | "
                  f"{prefill_tps:.0f} | {r['completion_tokens']} |")
    ctx.mdln()

    concs = [int(c) for c in args.concurrency.split(",") if c.strip()]
    if concs:
        ctx.mdln("## Throughput under concurrency\n")
        ctx.mdln("| batch | agg decode tok/s | per-stream tok/s | TTFT p50 (ms) | TTFT p99 (ms) | completed |")
        ctx.mdln("|------:|-----------------:|-----------------:|--------------:|--------------:|----------:|")
        cprompt = _make_prompt(args.conc_context) + "\n\nExplain in ~300 words how tensor parallelism shards a transformer."
        for n in concs:
            t0 = time.perf_counter()
            results = []
            with ThreadPoolExecutor(max_workers=n) as ex:
                futs = [ex.submit(chat_stream, ctx.endpoint, ctx.model,
                                   [{"role": "user", "content": cprompt}], args.gen_tokens,
                                   timeout=args.timeout, enable_thinking=not args.no_think)
                        for _ in range(n)]
                for f in as_completed(futs):
                    results.append(f.result())
            wall = time.perf_counter() - t0
            oks = [r for r in results if not r["error"]]
            if not oks:
                ctx.add("na", "concurrency", n, "error", "no completed requests", "")
                ctx.mdln(f"| {n} | ERR | - | - | - | 0 |")
                continue
            total_out = sum(r["completion_tokens"] for r in oks)
            ttfts = sorted(r["ttft"] * 1000 for r in oks)
            agg_tps = total_out / wall
            per_tps = statistics.mean(r["decode_tps"] for r in oks)
            ctx.add("na", "concurrency", n, "agg_decode_tps", round(agg_tps, 1), "tok/s")
            ctx.add("na", "concurrency", n, "per_stream_tps", round(per_tps, 2), "tok/s")
            ctx.add("na", "concurrency", n, "ttft_p50_ms", round(_pct(ttfts, 50), 1), "ms")
            ctx.add("na", "concurrency", n, "ttft_p99_ms", round(_pct(ttfts, 99), 1), "ms")
            ctx.mdln(f"| {n} | {agg_tps:.0f} | {per_tps:.1f} | {_pct(ttfts,50):.0f} | "
                      f"{_pct(ttfts,99):.0f} | {len(oks)}/{n} |")
        ctx.mdln()

# --------------------------------------------------------------------------- #
# Tier 3 : real single-shot workloads
# --------------------------------------------------------------------------- #

CODING_PROMPT = ("Write a Python function `merge_intervals(intervals)` that merges a list "
                  "of [start,end] pairs into sorted non-overlapping intervals, handling "
                  "empty input. Output ONLY one python code block.")
TOOL_PROMPT = "What is the current weather in Paris, France? Use the available tool."
_WEATHER_TOOL = [{"type": "function", "function": {
    "name": "get_weather", "description": "Get the current weather for a city.",
    "parameters": {"type": "object", "properties": {"city": {"type": "string"}},
                    "required": ["city"]}}}]

def _check_code(text):
    m = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    code = m.group(1) if m else text
    if "def merge_intervals" not in code:
        return False
    try:
        ns = {}
        exec(code, ns)
        f = ns.get("merge_intervals")
        return f([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]] and f([]) == []
    except Exception:
        return False

def _build_haystack(approx_tokens, passcode, depth=0.55):
    line = ("In the quarterly review, throughput remained stable across all regional "
            "clusters during the maintenance window. ")
    n = max(2, int(approx_tokens * 4) // len(line))
    lines = [line] * n
    lines[int(n * depth)] = f"IMPORTANT: the secret passcode is {passcode}. Remember it. "
    return "".join(lines)

def run_tier3(ctx, args):
    ctx.mdln(f"# Tier 3 — Real workloads ({ctx.run_id})\n")
    ctx.mdln("| workload | pass | E2E (s) | TTFT (ms) | decode tok/s | out toks |")
    ctx.mdln("|----------|:----:|--------:|----------:|-------------:|---------:|")

    # coding/tool_call are correctness-graded (pass/fail), not speed-graded -- a truncated
    # answer reads as "the model can't do this" when it really means "we didn't give it enough
    # room," which is a harness bug, not a model finding. Speed is measured separately (e2e_s,
    # ttft_ms, decode_tps are recorded either way) so raising this doesn't blur the two concerns.
    r = chat_stream(ctx.endpoint, ctx.model, [{"role": "user", "content": CODING_PROMPT}],
                     args.max_tokens, timeout=args.timeout, enable_thinking=not args.no_think)
    ok = _check_code(r["text"]) if not r["error"] else False
    _tier3_emit(ctx, "coding", ok, r)

    r = chat_stream(ctx.endpoint, ctx.model, [{"role": "user", "content": TOOL_PROMPT}],
                     args.max_tokens, timeout=args.timeout, tools=_WEATHER_TOOL,
                     enable_thinking=not args.no_think)
    called = any((tc.get("function", {}) or {}).get("name") == "get_weather" for tc in r["tool_calls"])
    _tier3_emit(ctx, "tool_call", called, r)

    passcode = "ZARQON-7741-MERIDIAN"
    haystack = _build_haystack(args.retrieval_context, passcode)
    q = haystack + "\n\nQUESTION: What is the secret passcode mentioned above? Reply with ONLY the passcode."
    r = chat_stream(ctx.endpoint, ctx.model, [{"role": "user", "content": q}], 256, timeout=args.timeout,
                     enable_thinking=not args.no_think)
    ok = passcode in r["text"].upper() if not r["error"] else False
    _tier3_emit(ctx, "long_ctx_retrieval", ok, r)
    ctx.mdln()

def _tier3_emit(ctx, name, ok, r):
    ctx.add("na", name, "na", "pass", 1 if ok else 0, "bool")
    ctx.add("na", name, "na", "e2e_s", round(r["total"], 2), "s")
    ctx.add("na", name, "na", "ttft_ms", round((r["ttft"] or 0) * 1000, 1), "ms")
    ctx.add("na", name, "na", "decode_tps", round(r["decode_tps"], 2), "tok/s")
    # coding/tool_call/long_ctx_retrieval are three genuinely different prompt/answer shapes
    # (short prompt+long code answer, short prompt+one tool call, long prompt+one-word answer)
    # -- the same prefill-vs-decode split as the eval domain breakdown, at task granularity.
    if r.get("prefill_ms") is not None:
        ctx.add("na", name, "na", "prefill_ms", round(r["prefill_ms"], 1), "ms")
        ctx.add("na", name, "na", "prefill_tps", round(r.get("prefill_tps", 0.0), 2), "tok/s")
    if r.get("reasoning_ms"):
        ctx.add("na", name, "na", "reasoning_ms", round(r["reasoning_ms"], 1), "ms")
    ctx.mdln(f"| {name} | {'✅' if ok else '❌'} | {r['total']:.1f} | {(r['ttft'] or 0)*1000:.0f} | "
              f"{r['decode_tps']:.1f} | {r['completion_tokens']} |")

# --------------------------------------------------------------------------- #
# Eval : graded scenario suite (see eval_scenarios.py)
# --------------------------------------------------------------------------- #

def run_eval(ctx, args):
    ctx.mdln(f"# Eval ({ctx.run_id})\n")
    ctx.mdln(f"- model `{ctx.model}` @ `{ctx.endpoint}` repeats `{args.repeats}`\n")

    def chat_fn(messages, tools, max_tokens):
        r = chat_stream(ctx.endpoint, ctx.model, messages, max_tokens,
                         tools=tools, timeout=args.timeout,
                         enable_thinking=not args.no_think)
        return r

    def progress(rec):
        print(f"  [eval] {rec['id']:<14} {rec['domain']:<20} score={rec['score']:.2f} "
              f"cons={rec['consistency']:.2f}")

    domains = args.domains.split(",") if args.domains else None
    artifact_dir = os.path.join(args.out_dir, "artifacts", ctx.run_id)
    res = ev.run_suite(chat_fn, repeats=args.repeats, domains=domains,
                        timeout=args.timeout, max_tokens=args.max_tokens, progress=progress,
                        artifact_dir=artifact_dir, efficiency_target_tps=args.efficiency_target_tps)
    ov = res["overall"]
    ts = res["trial_stats"]

    for k in ("quality", "reliability", "efficiency", "responsiveness", "localscore"):
        ctx.add("na", "overall", "na", k, round(ov[k], 1), "score0-100")
    ctx.add("na", "overall", "na", "median_latency_s", round(ov["median_latency_s"], 1), "s")
    ctx.add("na", "overall", "na", "mean_decode_tps", round(ov["mean_decode_tps"], 2), "tok/s")

    ctx.mdln(f"## LocalScore {ov['localscore']:.1f}/100\n")
    ctx.mdln("| component | score | weight |")
    ctx.mdln("|-----------|------:|-------:|")
    ctx.mdln(f"| Quality | {ov['quality']:.1f} | 45% |")
    ctx.mdln(f"| Reliability | {ov['reliability']:.1f} | 15% |")
    ctx.mdln(f"| Efficiency | {ov['efficiency']:.1f} | 20% |")
    ctx.mdln(f"| Responsiveness | {ov['responsiveness']:.1f} | 20% |")
    ctx.mdln(f"\nMedian latency {ov['median_latency_s']:.2f}s · mean decode {ov['mean_decode_tps']:.1f} tok/s "
              f"· {ov['n_scenarios']} scenarios\n")

    ctx.mdln("## Trial statistics\n")
    ctx.mdln("| metric | value | meaning |")
    ctx.mdln("|--------|------:|---------|")
    ctx.mdln(f"| Pass@1 | {ts['pass_at_1']}% | scenarios passing on at least 1 repeat |")
    ctx.mdln(f"| Pass@K | {ts['pass_at_k']}% | scenarios passing on ALL repeats |")
    ctx.mdln(f"| Reliability Gap | {ts['reliability_gap']}% | Pass@1 - Pass@K (flakiness cost) |")
    ctx.mdln(f"| Score StdDev | {ts['score_stddev']} | cross-scenario spread |\n")

    ctx.mdln("## Domain breakdown\n")
    ctx.mdln("*prefill/decode tok/s let you see which task types are prefill-bound (long "
              "prompts) vs decode-bound (short prompt, long answer) on this hardware -- "
              "reasoning_ms is the mean hidden-thinking time for domains that triggered it.*\n")
    ctx.mdln("| domain | n | quality | reliability | prefill tok/s | decode tok/s | reasoning (ms) |")
    ctx.mdln("|--------|--:|--------:|------------:|---------------:|-------------:|---------------:|")
    for d in res["domains"]:
        ctx.add("na", d["domain"], "na", "domain_quality", round(d["quality"], 1), "score0-100")
        ctx.add("na", d["domain"], "na", "domain_prefill_tps", round(d["prefill_tps"], 2), "tok/s")
        ctx.add("na", d["domain"], "na", "domain_decode_tps", round(d["decode_tps"], 2), "tok/s")
        if d["reasoning_ms"]:
            ctx.add("na", d["domain"], "na", "domain_reasoning_ms", round(d["reasoning_ms"], 1), "ms")
        ctx.mdln(f"| {d['domain']} | {d['n']} | {d['quality']:.1f} | {d['reliability']:.1f} | "
                  f"{d['prefill_tps']:.1f} | {d['decode_tps']:.1f} | {d['reasoning_ms']:.0f} |")

    ctx.mdln("\n## Per-scenario\n")
    ctx.mdln("| id | domain | score | consistency | latency |")
    ctx.mdln("|----|--------|------:|------------:|--------:|")
    for s in res["scenarios"]:
        ctx.add("na", s["id"], "na", "score", round(s["score"], 3), "frac", notes=s["domain"])
        # consistency/latency/decode_tps/scores_raw weren't previously written anywhere but the
        # human-readable .md report -- meaning a future methodology change (different
        # reliability formula, per-domain responsiveness, a different efficiency_target_tps)
        # couldn't be recomputed from history, only re-measured. Persisting the raw per-scenario
        # numbers so re-scoring later doesn't require re-running inference against the model.
        ctx.add("na", s["id"], "na", "consistency", round(s["consistency"], 3), "frac", notes=s["domain"])
        ctx.add("na", s["id"], "na", "latency_s", round(s["latency"], 2), "s", notes=s["domain"])
        ctx.add("na", s["id"], "na", "decode_tps", round(s["decode_tps"], 2), "tok/s", notes=s["domain"])
        if s.get("prefill_ms") is not None:
            ctx.add("na", s["id"], "na", "prefill_ms", round(s["prefill_ms"], 1), "ms", notes=s["domain"])
            ctx.add("na", s["id"], "na", "prefill_tps", round(s.get("prefill_tps", 0.0), 2), "tok/s",
                    notes=s["domain"])
        if s.get("reasoning_ms"):
            ctx.add("na", s["id"], "na", "reasoning_ms", round(s["reasoning_ms"], 1), "ms", notes=s["domain"])
            ctx.add("na", s["id"], "na", "reasoning_chars", round(s["reasoning_chars"]), "chars",
                    notes=s["domain"])
        ctx.add("na", s["id"], "na", "scores_raw", ";".join(str(round(x, 3)) for x in s["scores_raw"]),
                "raw", notes=s["domain"])
        if s.get("transcript_path"):
            ctx.add("na", s["id"], "na", "transcript", s["transcript_path"], "file", notes=s["domain"])
        ctx.mdln(f"| {s['id']} | {s['domain']} | {s['score']:.2f} | {s['consistency']:.2f} | {s['latency']:.1f}s |")
    ctx.mdln()

    if res.get("artifacts"):
        ctx.mdln("## Saved artifacts (visual domain)\n")
        for a in res["artifacts"]:
            ctx.mdln(f"- `{a['id']}` ({a['domain']}, score {a['score']:.2f}): `{a['path']}`")
            ctx.add("na", a["id"], "na", "artifact", a["path"], "file", notes=a["domain"])
        ctx.mdln()
        print(f"  -> {len(res['artifacts'])} artifact(s) saved under {os.path.join(args.out_dir, 'artifacts', ctx.run_id)}")

    print(f"\n=== LocalScore {ov['localscore']:.1f}/100 "
          f"(Q{ov['quality']:.0f} Rel{ov['reliability']:.0f} Eff{ov['efficiency']:.0f} "
          f"Resp{ov['responsiveness']:.0f}) "
          f"Pass@1={ts['pass_at_1']}% Pass@K={ts['pass_at_k']}% RelGap={ts['reliability_gap']}% ===")

# --------------------------------------------------------------------------- #
# vLLM lifecycle (local or SSH) — for the capacity command
# --------------------------------------------------------------------------- #

class VLLMManager:
    def __init__(self, cmd_template, model, port, ssh_host=None, startup_timeout=420):
        self.cmd_template = cmd_template
        self.model = model
        self.port = port
        self.ssh_host = ssh_host
        self.health_url = f"http://localhost:{port}/v1/models"
        self.startup_timeout = startup_timeout
        self.proc = None

    def stop(self):
        if self.ssh_host:
            subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no",
                             self.ssh_host, "pkill -9 -f 'vllm serve' || true"], capture_output=True)
        elif self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        time.sleep(3)

    def start(self, gpu_util):
        self.stop()
        cmd = self.cmd_template.format(model=self.model, gpu_util=gpu_util, port=self.port)
        print(f"[vllm] starting: {cmd}")
        if self.ssh_host:
            full = f"nohup {cmd} > /tmp/vllm_{self.port}.log 2>&1 & disown"
            subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no",
                             self.ssh_host, full], check=True)
        else:
            log = open(f"/tmp/vllm_{self.port}.log", "w")
            self.proc = subprocess.Popen(cmd.split(), stdout=log, stderr=subprocess.STDOUT)
        self._wait_healthy()

    def _wait_healthy(self):
        t0 = time.time()
        while time.time() - t0 < self.startup_timeout:
            try:
                with urllib.request.urlopen(self.health_url, timeout=5) as r:
                    if r.status == 200:
                        print(f"[vllm] healthy after {time.time()-t0:.0f}s")
                        return
            except Exception:
                pass
            time.sleep(5)
        raise RuntimeError(f"vLLM not healthy within {self.startup_timeout}s (see /tmp/vllm_{self.port}.log)")

# --------------------------------------------------------------------------- #
# Capacity : the twist — profile x gpu_util x concurrency
# --------------------------------------------------------------------------- #

def run_capacity_sweep(ctx, endpoint, model, gpu_util, profile_name, tasks,
                        concurrency_levels, max_tokens, timeout, enable_thinking=True):
    print(f"\n=== profile={profile_name} gpu_util={gpu_util} ===")
    baseline_acc = None
    ceiling = None
    first_row = None
    last_row = None
    for n in concurrency_levels:
        t0 = time.perf_counter()
        results = []

        def worker(i):
            task = tasks[i % len(tasks)]
            r = chat_stream(endpoint, model, task["messages"], max_tokens,
                             tools=task.get("tools"), timeout=timeout,
                             enable_thinking=enable_thinking)
            if r["error"]:
                return {"ok": False, "score": 0.0, "ttft": None, "prefill_ms": None,
                        "reasoning_ms": None, "prefill_tps": None, "decode_tps": None,
                        "tpot_ms": None}
            score = task["grader"](r["text"], r["tool_calls"])
            return {"ok": True, "score": score, "ttft": r["ttft"],
                    "prefill_ms": r.get("prefill_ms"), "reasoning_ms": r.get("reasoning_ms"),
                    "prefill_tps": r.get("prefill_tps"), "decode_tps": r.get("decode_tps"),
                    "tpot_ms": r.get("tpot_ms")}

        with ThreadPoolExecutor(max_workers=n) as ex:
            futs = [ex.submit(worker, i) for i in range(n)]
            for f in as_completed(futs):
                results.append(f.result())
        wall = time.perf_counter() - t0

        oks = [r for r in results if r["ok"]]
        error_rate = 1 - len(oks) / len(results) if results else 1.0
        mean_acc = statistics.mean(r["score"] for r in oks) if oks else 0.0
        ttfts = [r["ttft"] * 1000 for r in oks if r["ttft"] is not None]
        # Isolates how much of TTFT is real prefill/queue time vs. hidden reasoning generation --
        # confirmed directly this session that TTFT swings under concurrency (e.g. 8s at one
        # level, 140s at the next for the same model) were being read as if they were all
        # queueing/prefill contention, when for a reasoning model most of that is actually
        # variable-length hidden thinking, a different phenomenon with a different fix.
        prefills = [r["prefill_ms"] for r in oks if r.get("prefill_ms") is not None]
        reasonings = [r["reasoning_ms"] for r in oks if r.get("reasoning_ms")]
        # prefill_tps/decode_tps per profile (task type) under load -- orchestrator/coding_agent/
        # chat_agent (capacity) and hermes (hermes) are genuinely different prompt/answer shapes,
        # so this is the same "which task type suits GB10" question the domain breakdown answers
        # for eval, but under concurrent load instead of single-stream.
        prefill_tps_vals = [r["prefill_tps"] for r in oks if r.get("prefill_tps")]
        decode_tps_vals = [r["decode_tps"] for r in oks if r.get("decode_tps")]
        # Inter-token latency (TPOT) per request under load -- chat_stream() already computes
        # this per-request but the worker previously dropped it on the floor, so only a mean
        # decode_tps was ever visible; p50/p95 here answer "how consistent is token-by-token
        # pacing under concurrency," not just "what's the average," matching how ttft_p50/p95
        # already separate typical from tail latency for time-to-first-token.
        tpots = [r["tpot_ms"] for r in oks if r.get("tpot_ms")]
        msgs_per_min = (len(oks) / wall) * 60 if wall > 0 else 0.0
        if baseline_acc is None:
            baseline_acc = mean_acc

        breaking = error_rate > 0.10 or (baseline_acc > 0 and mean_acc < 0.70 * baseline_acc)
        if breaking and ceiling is None:
            ceiling = n

        ctx.add(gpu_util, profile_name, n, "accuracy", round(mean_acc, 3), "frac")
        ctx.add(gpu_util, profile_name, n, "error_rate", round(error_rate, 3), "frac")
        ctx.add(gpu_util, profile_name, n, "msgs_per_min", round(msgs_per_min, 1), "msg/min")
        ctx.add(gpu_util, profile_name, n, "ttft_p50_ms", round(_pct(ttfts, 50), 1), "ms")
        ctx.add(gpu_util, profile_name, n, "ttft_p95_ms", round(_pct(ttfts, 95), 1), "ms")
        if tpots:
            ctx.add(gpu_util, profile_name, n, "tpot_p50_ms", round(_pct(tpots, 50), 1), "ms")
            ctx.add(gpu_util, profile_name, n, "tpot_p95_ms", round(_pct(tpots, 95), 1), "ms")
        ctx.add(gpu_util, profile_name, n, "prefill_p50_ms", round(_pct(prefills, 50), 1), "ms")
        if reasonings:
            ctx.add(gpu_util, profile_name, n, "reasoning_p50_ms", round(_pct(reasonings, 50), 1), "ms")
        if prefill_tps_vals:
            ctx.add(gpu_util, profile_name, n, "prefill_tps",
                    round(statistics.mean(prefill_tps_vals), 2), "tok/s")
        if decode_tps_vals:
            ctx.add(gpu_util, profile_name, n, "decode_tps",
                    round(statistics.mean(decode_tps_vals), 2), "tok/s")

        flag = "  <-- CEILING" if breaking else ""
        print(f"  conc={n:<4} acc={mean_acc:.2f} err={error_rate:.0%} "
              f"msgs/min={msgs_per_min:.1f} ttft_p50={_pct(ttfts,50):.0f}ms "
              f"(prefill_p50={_pct(prefills,50):.0f}ms"
              + (f" reasoning_p50={_pct(reasonings,50):.0f}ms" if reasonings else "") + f"){flag}")
        last_row = (n, mean_acc, error_rate, msgs_per_min, _pct(ttfts, 50))
        if first_row is None:
            first_row = last_row
        if breaking:
            break

    ctx.add(gpu_util, profile_name, ceiling or concurrency_levels[-1], "capacity_ceiling",
             ceiling or -1, "concurrency",
             notes="max sustainable concurrency; -1 = not reached in sweep")
    return first_row, last_row, ceiling

def _parse_concurrency(spec, safety_cap=256):
    """'auto' escalates 1,2,4,8,... (doubling) until the safety cap — so the sweep in
    run_capacity_sweep (which already breaks as soon as it detects a ceiling) finds each
    model's real breaking point instead of stopping at whatever fixed list you guessed."""
    if spec.strip().lower() == "auto":
        levels, n = [], 1
        while n <= safety_cap:
            levels.append(n)
            n *= 2
        return levels
    return [int(x) for x in spec.split(",") if x.strip()]

def run_capacity(ctx, args):
    ctx.mdln(f"# Capacity ({ctx.run_id})\n")
    # Output cap (--max-tokens) this command was actually invoked with -- for the detailed
    # leaderboard's "output cap" column. Not derivable after the fact from any other measurement
    # (a short answer under a generous cap looks identical to a short answer under a tight one),
    # so it has to be recorded at invocation time.
    ctx.add("na", "config", "na", "config_max_tokens", args.max_tokens, "tokens")
    profiles = ap.get_profiles([p.strip() for p in args.profiles.split(",")],
                                profiles_file=args.profiles_file)
    gpu_utils = [float(x) for x in args.gpu_utils.split(",") if x.strip()]
    concurrency_levels = _parse_concurrency(args.concurrency, args.max_concurrency)
    mgr = VLLMManager(args.vllm_cmd, ctx.model, args.vllm_port, ssh_host=args.ssh_host)

    all_results = {}
    for gpu_util in gpu_utils:
        if not args.skip_restart:
            mgr.start(gpu_util)
        else:
            print(f"[vllm] --skip-restart: assuming endpoint already at gpu_util={gpu_util}")
        for name, tasks in profiles.items():
            first_row, last_row, ceiling = run_capacity_sweep(ctx, ctx.endpoint, ctx.model, gpu_util, name,
                                                                tasks, concurrency_levels, args.max_tokens,
                                                                args.timeout, enable_thinking=not args.no_think)
            all_results[(gpu_util, name)] = (last_row, ceiling)
    if not args.skip_restart:
        mgr.stop()

    ctx.mdln("## Capacity summary\n")
    ctx.mdln("| gpu_util | profile | ceiling | acc@ceiling | msgs/min@ceiling | TTFT p50@ceiling (ms) |")
    ctx.mdln("|---------:|---------|--------:|------------:|------------------:|-----------------------:|")
    print("\n=== CAPACITY SUMMARY ===")
    for (gpu_util, name), (last_row, ceiling) in all_results.items():
        if not last_row:
            continue
        n, acc, err, mpm, ttft50 = last_row
        ceil_label = str(ceiling) if ceiling else f">{concurrency_levels[-1]}"
        ctx.mdln(f"| {gpu_util} | {name} | {ceil_label} | {acc:.2f} | {mpm:.1f} | {ttft50:.0f} |")
        print(f"gpu_util={gpu_util:<6} profile={name:<14} ceiling={ceil_label:<6} "
              f"acc={acc:.2f} msgs/min={mpm:.1f} ttft_p50={ttft50:.0f}ms")
    ctx.mdln()

# --------------------------------------------------------------------------- #
# Hermes benchmark : composite score for running a Hermes-style agent harness
# — task quality (tool use / web search / long-context recall / multi-turn
# state) + capacity ceiling on that same task shape + responsiveness at the
# ceiling, rolled into one Hermes Score. Assumes your server is already
# running at --gpu-util (this command doesn't manage vLLM lifecycle).
# --------------------------------------------------------------------------- #

def run_hermes(ctx, args):
    ctx.mdln(f"# Hermes Benchmark ({ctx.run_id})\n")
    ctx.mdln(f"- model `{ctx.model}` @ `{ctx.endpoint}` (labeled gpu_util `{args.gpu_util}`)\n")
    ctx.add("na", "config", "na", "config_max_tokens", args.max_tokens, "tokens")

    profiles = ap.get_profiles(["hermes"], profiles_file=args.profiles_file)
    tasks = profiles["hermes"]

    ctx.mdln("## Task quality (single-shot, no concurrent load)\n")
    ctx.mdln("| task | score |")
    ctx.mdln("|------|------:|")
    scores = []
    prefill_tps_vals, decode_tps_vals = [], []
    for task in tasks:
        r = chat_stream(ctx.endpoint, ctx.model, task["messages"], args.max_tokens,
                         tools=task.get("tools"), timeout=args.timeout,
                         enable_thinking=not args.no_think)
        score = 0.0 if r["error"] else task["grader"](r["text"], r["tool_calls"])
        scores.append(score)
        if r.get("prefill_tps"):
            prefill_tps_vals.append(r["prefill_tps"])
        if r.get("decode_tps"):
            decode_tps_vals.append(r["decode_tps"])
        ctx.add(args.gpu_util, "hermes", 1, "task_score", round(score, 3), "frac", notes=task["id"])
        ctx.mdln(f"| {task['id']} | {score:.2f} |")
    quality = (statistics.mean(scores) * 100) if scores else 0.0
    ctx.mdln(f"\nMean task quality: **{quality:.1f}/100**\n")
    if prefill_tps_vals:
        ctx.add(args.gpu_util, "hermes", 1, "baseline_prefill_tps",
                round(statistics.mean(prefill_tps_vals), 2), "tok/s")
    if decode_tps_vals:
        ctx.add(args.gpu_util, "hermes", 1, "baseline_decode_tps",
                round(statistics.mean(decode_tps_vals), 2), "tok/s")

    concurrency_levels = _parse_concurrency(args.concurrency, args.max_concurrency)
    ctx.mdln("## Capacity sweep (hermes task shape)\n")
    first_row, last_row, ceiling = run_capacity_sweep(ctx, ctx.endpoint, ctx.model, args.gpu_util, "hermes",
                                                        tasks, concurrency_levels, args.max_tokens, args.timeout,
                                                        enable_thinking=not args.no_think)
    n, acc, err, mpm, ttft50 = last_row if last_row else (0, 0.0, 1.0, 0.0, 0.0)
    ceiling_val = ceiling or concurrency_levels[-1]

    # Confirmed directly: using last_row's TTFT here measured "how fast does it respond at
    # whatever concurrency the sweep happened to stop at" -- for a model with a HIGH ceiling
    # (target_ceiling=16 easily cleared, sweep keeps escalating up to the 256 safety cap before
    # stopping), that's TTFT under 256-way concurrent load, not normal single-user use. Real
    # example: nvidia/Gemma-4-26B-A4B-NVFP4 measured ttft_p50=70ms at n=1 but 4419ms at n=256 --
    # a 63x difference -- and the old formula scored its Responsiveness at 33.9/100 using the
    # 4419ms figure, when what a user actually experiences (their own request, not sharing the
    # box with 255 others) is the 70ms figure. Higher-capacity models were being penalized MORE
    # on responsiveness precisely because they didn't break early and got swept further. Use
    # first_row's TTFT (the lowest concurrency tested, i.e. baseline single-user latency) instead
    # -- capacity_norm already separately rewards/measures how far it scales.
    ttft_baseline = first_row[4] if first_row else ttft50
    capacity_norm = min(100.0, (ceiling_val / args.target_ceiling) * 100.0)
    responsiveness_norm = (100.0 if ttft_baseline <= 0 else
                            max(0.0, min(100.0, (args.target_ttft_ms / ttft_baseline) * 100.0)))
    hermes_score = 0.5 * quality + 0.3 * capacity_norm + 0.2 * responsiveness_norm

    ctx.add(args.gpu_util, "hermes", ceiling_val, "quality", round(quality, 1), "score0-100")
    ctx.add(args.gpu_util, "hermes", ceiling_val, "capacity_norm", round(capacity_norm, 1), "score0-100")
    ctx.add(args.gpu_util, "hermes", ceiling_val, "responsiveness_norm", round(responsiveness_norm, 1), "score0-100")
    ctx.add(args.gpu_util, "hermes", ceiling_val, "hermes_score", round(hermes_score, 1), "score0-100")

    ctx.mdln(f"\n## Hermes Score: {hermes_score:.1f}/100\n")
    ctx.mdln("| component | value | weight |")
    ctx.mdln("|---|---:|---:|")
    ctx.mdln(f"| Task quality | {quality:.1f} | 50% |")
    ctx.mdln(f"| Capacity (ceiling={ceiling_val}, target={args.target_ceiling}) | {capacity_norm:.1f} | 30% |")
    ctx.mdln(f"| Responsiveness (baseline TTFT p50={ttft_baseline:.0f}ms @ n={concurrency_levels[0]}, "
              f"target={args.target_ttft_ms:.0f}ms) | {responsiveness_norm:.1f} | 20% |")
    ctx.mdln()

    print(f"\n=== Hermes Score {hermes_score:.1f}/100 "
          f"(Quality={quality:.1f} Capacity={capacity_norm:.1f} Responsiveness={responsiveness_norm:.1f}) "
          f"ceiling={ceiling_val} ===")

# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def build_ctx(args, cmd):
    return Ctx(label=args.label, cmd=cmd, model=getattr(args, "model", "") or "",
               endpoint=getattr(args, "endpoint", "") or "", out_dir=args.out_dir)

def main():
    p = argparse.ArgumentParser(description="spark-bench-plus")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, need_model=True):
        sp.add_argument("--label", required=True)
        sp.add_argument("--out-dir", default=DEFAULT_OUT)
        if need_model:
            sp.add_argument("--endpoint", required=True)
            sp.add_argument("--model", required=True)
            sp.add_argument("--timeout", type=int, default=300)

    s1 = sub.add_parser("interconnect", aliases=["tier1"]); common(s1, need_model=False)
    s1.add_argument("--peer-ssh", default="")
    s1.add_argument("--links", default="")

    s2 = sub.add_parser("speed", aliases=["tier2"]); common(s2)
    s2.add_argument("--contexts", default="4096")
    s2.add_argument("--concurrency", default="1,8")
    s2.add_argument("--conc-context", type=int, default=1024)
    s2.add_argument("--gen-tokens", type=int, default=256)
    s2.add_argument("--no-think", action="store_true",
                     help="disable reasoning-model thinking mode via chat_template_kwargs -- "
                          "for a -nothink leaderboard entry, this should match whatever eval/"
                          "capacity/hermes were run with, or the entry mixes thinking-on speed "
                          "numbers into an otherwise thinking-off profile")

    s3 = sub.add_parser("checks", aliases=["tier3"]); common(s3)
    s3.add_argument("--max-tokens", type=int, default=2048,
                     help="coding/tool_call are correctness-graded, not speed-graded -- raise "
                          "this if a model's answers are being cut off before completion")
    s3.add_argument("--no-think", action="store_true",
                     help="disable reasoning-model thinking mode via chat_template_kwargs -- "
                          "for a -nothink leaderboard entry, this should match whatever eval/"
                          "capacity/hermes were run with, or the entry mixes thinking-on "
                          "coding/tool_call/long_ctx results into an otherwise thinking-off profile")
    s3.add_argument("--retrieval-context", type=int, default=8192)

    se = sub.add_parser("eval"); common(se)
    se.add_argument("--repeats", type=int, default=2)
    se.add_argument("--domains", default="")
    se.add_argument("--efficiency-target-tps", type=float, default=80.0,
                     help="decode tok/s treated as fully-efficient (100 score); tune to your box")
    se.add_argument("--max-tokens", type=int, default=512,
                     help="per-scenario generation cap -- correctness-graded, not speed-graded, "
                          "so this should be raised for reasoning models rather than left at a "
                          "size that can truncate a correct-but-slow answer into a wrong one")
    se.add_argument("--no-think", action="store_true",
                     help="disable reasoning-model thinking mode via chat_template_kwargs "
                          "(no-op for models without a thinking mode)")

    sc = sub.add_parser("capacity"); common(sc)
    sc.add_argument("--profiles", default="orchestrator,coding_agent,chat_agent")
    sc.add_argument("--profiles-file", default=None,
                     help="JSON file with extra/custom profiles — see agent_profiles.py schema")
    sc.add_argument("--gpu-utils", default="0.85")
    sc.add_argument("--concurrency", default="1,2,4,8,16,32",
                     help="comma-separated list, or 'auto' to escalate (double each round) until "
                          "the ceiling is found or --max-concurrency is hit")
    sc.add_argument("--max-concurrency", type=int, default=256,
                     help="safety cap used when --concurrency auto")
    sc.add_argument("--max-tokens", type=int, default=512)
    sc.add_argument("--no-think", action="store_true",
                     help="disable reasoning-model thinking mode via chat_template_kwargs "
                          "(no-op for models without a thinking mode)")
    sc.add_argument("--skip-restart", action="store_true")
    sc.add_argument("--vllm-cmd", default="vllm serve {model} --gpu-memory-utilization {gpu_util} --port {port}")
    sc.add_argument("--vllm-port", type=int, default=8000)
    sc.add_argument("--ssh-host", default=None)

    sh = sub.add_parser("hermes"); common(sh)
    sh.add_argument("--gpu-util", type=float, default=0.85,
                     help="label only — this doesn't manage vLLM lifecycle, it assumes your "
                          "server is already running at this gpu_util")
    sh.add_argument("--profiles-file", default=None,
                     help="JSON file overriding/extending the built-in 'hermes' profile — see "
                          "agent_profiles.py schema")
    sh.add_argument("--concurrency", default="auto",
                     help="comma-separated list, or 'auto' (default) to escalate until the "
                          "ceiling is found or --max-concurrency is hit")
    sh.add_argument("--max-concurrency", type=int, default=256)
    sh.add_argument("--max-tokens", type=int, default=512)
    sh.add_argument("--no-think", action="store_true",
                     help="disable reasoning-model thinking mode via chat_template_kwargs "
                          "(no-op for models without a thinking mode)")
    sh.add_argument("--target-ceiling", type=int, default=16,
                     help="concurrent hermes-shaped sessions considered full score (100) for "
                          "the capacity component")
    sh.add_argument("--target-ttft-ms", type=float, default=1500.0,
                     help="TTFT (ms) considered full score (100) for the responsiveness component")

    args = p.parse_args()
    # Old tier1/tier2/tier3 names still work (argparse aliases above) but always normalize to
    # the canonical name here so the CSV's "cmd" column stays consistent regardless of which
    # name was actually typed on the command line.
    LEGACY_CMD_NAMES = {"tier1": "interconnect", "tier2": "speed", "tier3": "checks"}
    args.cmd = LEGACY_CMD_NAMES.get(args.cmd, args.cmd)
    ctx = build_ctx(args, args.cmd)

    if args.cmd == "interconnect":
        run_tier1(ctx, args)
    elif args.cmd == "speed":
        run_tier2(ctx, args)
    elif args.cmd == "checks":
        run_tier3(ctx, args)
    elif args.cmd == "eval":
        run_eval(ctx, args)
    elif args.cmd == "hermes":
        run_hermes(ctx, args)
    elif args.cmd == "capacity":
        run_capacity(ctx, args)

    ctx.flush()

if __name__ == "__main__":
    main()
