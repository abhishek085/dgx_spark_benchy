#!/usr/bin/env python3
"""
detailed_leaderboard.py — build results/DETAILED_LEADERBOARD.md, a per-request-shape performance
detail view alongside the main leaderboard.py.

Different purpose from leaderboard.py: that one answers "which model should I pick" with composite
scores (LocalScore, Hermes Score) and one row per model. This one answers "exactly how was that
number produced" -- server version, the literal `vllm serve` command, configured context length,
output-token cap, and per-concurrency-level tail latency (p50/p95 TTFT and inter-token latency),
not just the mean. One row per (model, label, profile, concurrency level) from the `capacity` and
`hermes` commands' own sweep data -- no new measurement, a new view over spark_bench_plus.csv,
same "raw data first, presentation second" split leaderboard.py's composite scores already follow
(see METHODOLOGY.md).

Added 2026-08-16 per explicit request for a vLLM-benchmark-style report: model-server version,
command line, context length, output cap, concurrency, median/p95 TTFT, median/p95 inter-token
latency, decode tokens/sec, VRAM peak, and prompt-level quality results.

Caveat that matters when reading this: p95 TTFT/TPOT, the server version, the full command line,
and the output-token cap were only recently added to the CSV schema (this same session) -- runs
from before that will show "—" in those columns. Re-run a model to backfill them; nothing here is
retroactively computable from what older runs already measured.

Usage:
  ./detailed_leaderboard.py                 # print markdown to stdout
  ./detailed_leaderboard.py --write         # also write results/DETAILED_LEADERBOARD.md
"""
import argparse
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leaderboard import caveat_for, load_rows, _num, _base_model_name, _fmt_context, DEFAULT_CSV

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "results", "DETAILED_LEADERBOARD.md")


def _latest_run_id(rows, label, cmd):
    """Scope to a label's single latest run_id for the given cmd -- same reasoning as
    leaderboard.py's coding_accuracy and context_scaling fixes: a label accumulates rows across
    every re-run, and without this scoping a stale row could silently sit alongside a fresh one."""
    candidates = [(r["run_id"], r["timestamp"]) for r in rows
                  if r["label"] == label and r["cmd"] == cmd]
    if not candidates:
        return None
    return max(candidates, key=lambda c: c[1])[0]


def build_server_config(rows):
    """One entry per label: vLLM version, configured max-model-len, and the literal serve
    command -- from the "startup"/"config" rows write_server_config persists at launch time.
    Scoped to the latest "startup" run_id per label, same reasoning as _latest_run_id above."""
    configs = {}
    by_label = defaultdict(list)
    for r in rows:
        if r["cmd"] == "startup":
            by_label[r["label"]].append(r)
    for label, rs in by_label.items():
        latest_run_id = _latest_run_id(rows, label, "startup")
        rs = [r for r in rs if r["run_id"] == latest_run_id]
        cfg = {"model": next((r["model"] for r in rs if r.get("model")), "")}
        for r in rs:
            if r["metric"] == "config_vllm_version":
                cfg["vllm_version"] = r["value"]
            elif r["metric"] == "config_max_model_len":
                cfg["max_model_len"] = _num(r["value"])
            elif r["metric"] == "config_serve_command":
                cfg["serve_command"] = r["value"]
            elif r["metric"] == "load_time_s":
                cfg["load_time_s"] = _num(r["value"])
        configs[label] = cfg
    return configs


def build_vram_peak(rows):
    """Peak GPU memory used, one number per label -- a property of the whole serving session
    (GpuTelemetry samples continuously), not per-request, so the same value applies to every
    concurrency-level row for that label."""
    peaks = {}
    by_label = defaultdict(list)
    for r in rows:
        if r["cmd"] == "telemetry" and r["metric"] == "peak_mem_used_gb":
            by_label[r["label"]].append((r["timestamp"], _num(r["value"])))
    for label, vals in by_label.items():
        vals = [v for v in vals if v[1] is not None]
        if vals:
            peaks[label] = max(vals, key=lambda v: v[0])[1]
    return peaks


def build_output_caps(rows):
    """The --max-tokens each command was actually invoked with, per (label, cmd) -- capacity and
    hermes can be run with different caps, so this isn't collapsed to one number per label."""
    caps = {}
    for r in rows:
        if r["metric"] == "config_max_tokens":
            v = _num(r["value"])
            if v is not None:
                caps[(r["label"], r["cmd"])] = v
    return caps


def build_detail_rows(rows):
    """One row per (label, cmd, profile, concurrency) -- the actual sweep data from capacity's
    orchestrator/coding_agent/chat_agent profiles and hermes's own sweep. Scoped to each label's
    latest run per cmd, matching the config-table scoping above."""
    server_config = build_server_config(rows)
    vram_peaks = build_vram_peak(rows)
    output_caps = build_output_caps(rows)

    # Scope every (label, cmd) pair to its own latest run_id before grouping -- same reasoning as
    # _latest_run_id's other callers: a label accumulates capacity/hermes rows across every
    # re-run, and grouping without this scoping would silently mix an old sweep's concurrency=1
    # row with a fresh sweep's concurrency=32 row under the same key.
    latest_run_ids = {(r["label"], r["cmd"]): _latest_run_id(rows, r["label"], r["cmd"])
                       for r in rows if r["cmd"] in ("capacity", "hermes")}

    model_by_label = {}
    grouped = defaultdict(dict)  # (label, cmd, profile, concurrency) -> {metric: value}
    for r in rows:
        if r["cmd"] not in ("capacity", "hermes"):
            continue
        if not str(r["concurrency"]).isdigit():
            continue
        if r["run_id"] != latest_run_ids.get((r["label"], r["cmd"])):
            continue
        model_by_label[r["label"]] = r.get("model") or model_by_label.get(r["label"], "")
        key = (r["label"], r["cmd"], r["profile_or_workload"], int(r["concurrency"]))
        v = _num(r["value"])
        if v is not None:
            grouped[key][r["metric"]] = v

    detail = []
    for (label, cmd, profile, conc), metrics in grouped.items():
        cfg = server_config.get(label, {})
        detail.append({
            "model": model_by_label.get(label, cfg.get("model", "")),
            "label": label, "cmd": cmd, "profile": profile, "concurrency": conc,
            "vllm_version": cfg.get("vllm_version"),
            "serve_command": cfg.get("serve_command"),
            "max_model_len": cfg.get("max_model_len"),
            "output_cap": output_caps.get((label, cmd)),
            "quality": metrics.get("accuracy"),
            "ttft_p50_ms": metrics.get("ttft_p50_ms"),
            "ttft_p95_ms": metrics.get("ttft_p95_ms"),
            "tpot_p50_ms": metrics.get("tpot_p50_ms"),
            "tpot_p95_ms": metrics.get("tpot_p95_ms"),
            "decode_tps": metrics.get("decode_tps"),
            "vram_peak_gb": vram_peaks.get(label),
        })
    return sorted(detail, key=lambda d: (d["model"], d["label"], d["cmd"], d["profile"], d["concurrency"]))


def _f(v, digits=0, suffix=""):
    return "—" if v is None else f"{v:.{digits}f}{suffix}"


def render_config_table(server_config):
    lines = [
        "## Server configuration\n",
        "*Exactly how each model was launched -- vLLM build, the configured context ceiling, and "
        "the literal serve command. One row per model; unlike the detail table below, this "
        "doesn't vary by concurrency.*\n",
        "| model | label | server version | context length | load time |",
        "|---|---|---|---:|---:|",
    ]
    for label, cfg in sorted(server_config.items()):
        ctx = _fmt_context(int(cfg["max_model_len"])) if cfg.get("max_model_len") else "—"
        lines.append(
            f"| {cfg.get('model') or '—'}{'*' if caveat_for(label) else ''} | {label} | {cfg.get('vllm_version') or '—'} | "
            f"{ctx} | {_f(cfg.get('load_time_s'), 0, 's')} |"
        )
    lines.append("")
    lines.append("\\* comes with a caveat -- served through a different engine than vLLM (llama.cpp / "
                 "SGLang), served with non-default vLLM settings from the model's own official recipe "
                 "(e.g. speculative decoding), or a known parser gap. The exact reason for each is in "
                 "the Overall leaderboard footnotes and METHODOLOGY.md.\n")
    lines.append("<details><summary>Full serve command per model</summary>\n")
    for label, cfg in sorted(server_config.items()):
        cmd = cfg.get("serve_command")
        if cmd:
            lines.append(f"**{label}**\n```\n{cmd}\n```\n")
    lines.append("</details>\n")
    return "\n".join(lines) + "\n"


def render_detail_table(detail):
    lines = [
        "## Per-concurrency performance detail\n",
        "*One row per (model, workload profile, concurrency level), from the `capacity`/`hermes` "
        "sweep data -- not an average across every concurrency level tested, each row is its own "
        "measured point. `quality` is the mean task-accuracy at that specific concurrency level "
        "(the same accuracy capacity/hermes use to detect a capacity ceiling). p50/p95 are real "
        "percentiles across the concurrent requests at that level, not single-sample numbers.*\n",
        "*Columns that read `—` throughout: p95 TTFT, TPOT (either percentile), and output cap "
        "were only added to this project's CSV schema in this same session -- they'll populate "
        "the next time a model is actually re-run, not retroactively for older data.*\n",
    ]
    if not detail:
        lines.append("_No `capacity`/`hermes` sweep data recorded yet._\n")
        return "\n".join(lines) + "\n"

    lines += [
        "| model | label | profile | concurrency | output cap | quality | "
        "TTFT p50/p95 (ms) | TPOT p50/p95 (ms) | decode tok/s | VRAM peak (GB) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for d in detail:
        ttft = f"{_f(d['ttft_p50_ms'])} / {_f(d['ttft_p95_ms'])}"
        tpot = f"{_f(d['tpot_p50_ms'])} / {_f(d['tpot_p95_ms'])}"
        quality_pct = f"{d['quality']*100:.0f}%" if d["quality"] is not None else "—"
        lines.append(
            f"| {d['model'] or '—'} | {d['label']} | {d['profile']} | {d['concurrency']} | "
            f"{_f(d['output_cap'])} | {quality_pct} | {ttft} | {tpot} | "
            f"{_f(d['decode_tps'], 1)} | {_f(d['vram_peak_gb'], 1)} |"
        )
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Build results/DETAILED_LEADERBOARD.md")
    ap.add_argument("--csv", default=DEFAULT_CSV)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        print(f"no results yet at {args.csv} — run a benchmark first.")
        return

    rows = load_rows(args.csv)
    server_config = build_server_config(rows)
    detail = build_detail_rows(rows)

    text = "\n".join([
        "# dgx_spark_benchy — detailed leaderboard\n",
        f"_generated from `{os.path.relpath(args.csv, HERE)}`, {len(detail)} "
        f"(model, profile, concurrency) rows across {len(server_config)} models_\n",
        "*A companion to [LEADERBOARD.md](LEADERBOARD.md), not a replacement -- that one answers "
        "\"which model should I pick\" with composite scores; this one answers \"exactly how was "
        "that number produced.\" See [METHODOLOGY.md](../METHODOLOGY.md) for how everything here "
        "is measured.*\n",
        render_config_table(server_config),
        render_detail_table(detail),
    ])
    print(text)

    if args.write:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w") as f:
            f.write(text)
        print(f"\n-> wrote {args.out}")


if __name__ == "__main__":
    main()
