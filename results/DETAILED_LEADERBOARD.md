# dgx_spark_benchy — detailed leaderboard

_generated from `results/spark_bench_plus.csv`, 392 (model, profile, concurrency) rows across 18 models_

*A companion to [LEADERBOARD.md](LEADERBOARD.md), not a replacement -- that one answers "which model should I pick" with composite scores; this one answers "exactly how was that number produced." See [METHODOLOGY.md](../METHODOLOGY.md) for how everything here is measured.*

## Server configuration

*Exactly how each model was launched -- vLLM build, the configured context ceiling, and the literal `vllm serve` command. One row per model; unlike the detail table below, this doesn't vary by concurrency.*

| model | label | vLLM version | context length | load time |
|---|---|---|---:|---:|
| google/gemma-4-12B-it | google-gemma-4-12b-it | — | — | 292s |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | — | — | 251s |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | — | — | 181s |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | — | — | 282s |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | — | — | 201s |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | — | — | 292s |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | — | — | 352s |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | — | — | 735s |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | — | — | 231s |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | — | — | 131s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | — | — | 121s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | — | — | 332s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | — | — | 121s |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | — | — | 925s |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | — | — | 221s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | — | — | 364s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | — | — | 141s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | — | — | 141s |

<details><summary>Full serve command per model</summary>

</details>


## Per-concurrency performance detail

*One row per (model, workload profile, concurrency level), from the `capacity`/`hermes` sweep data -- not an average across every concurrency level tested, each row is its own measured point. `quality` is the mean task-accuracy at that specific concurrency level (the same accuracy capacity/hermes use to detect a capacity ceiling). p50/p95 are real percentiles across the concurrent requests at that level, not single-sample numbers.*

*Columns that read `—` throughout: p95 TTFT, TPOT (either percentile), and output cap were only added to this project's CSV schema in this same session -- they'll populate the next time a model is actually re-run, not retroactively for older data.*

| model | label | profile | concurrency | output cap | quality | TTFT p50/p95 (ms) | TPOT p50/p95 (ms) | decode tok/s | VRAM peak (GB) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | chat_agent | 1 | — | 100% | 85 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | chat_agent | 2 | — | 100% | 56 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | chat_agent | 4 | — | 80% | 84 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | chat_agent | 8 | — | 70% | 87 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | chat_agent | 16 | — | 69% | 70 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 1 | — | 100% | 77 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 2 | — | 100% | 55 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 4 | — | 100% | 141 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 8 | — | 100% | 104 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 16 | — | 81% | 101 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | coding_agent | 32 | — | 98% | 140 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | orchestrator | 1 | — | 0% | 0 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | hermes | 1 | — | 100% | 56 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | hermes | 2 | — | 100% | 58 / — | — / — | — | — |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | hermes | 4 | — | 73% | 59 / — | — / — | — | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | chat_agent | 1 | — | 100% | 166 / — | — / — | 12.3 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | chat_agent | 2 | — | 100% | 169 / — | — / — | 12.3 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | chat_agent | 4 | — | 100% | 173 / — | — / — | 12.2 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | chat_agent | 8 | — | 100% | 178 / — | — / — | 12.1 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | chat_agent | 16 | — | 100% | 188 / — | — / — | 11.9 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 1 | — | 100% | 100 / — | — / — | 12.3 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 2 | — | 100% | 170 / — | — / — | 12.2 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 4 | — | 100% | 180 / — | — / — | 12.2 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 8 | — | 100% | 207 / — | — / — | 12.0 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 16 | — | 100% | 233 / — | — / — | 11.7 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | coding_agent | 32 | — | 100% | 269 / — | — / — | 11.0 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | orchestrator | 1 | — | 0% | 0 / — | — / — | — | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | hermes | 1 | — | 100% | 160 / — | — / — | 12.4 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | hermes | 2 | — | 100% | 166 / — | — / — | 12.3 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | hermes | 4 | — | 100% | 170 / — | — / — | 12.3 | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 1 | — | 100% | 266 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 2 | — | 100% | 272 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 4 | — | 100% | 274 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 8 | — | 100% | 300 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 16 | — | 81% | 374 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | chat_agent | 32 | — | 69% | 442 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 1 | — | 100% | 268 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 2 | — | 100% | 257 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 4 | — | 100% | 287 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 8 | — | 100% | 323 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 16 | — | 100% | 415 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | coding_agent | 32 | — | 100% | 634 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | orchestrator | 1 | — | 100% | 1113 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | orchestrator | 2 | — | 100% | 1081 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | orchestrator | 4 | — | 88% | 1025 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | orchestrator | 8 | — | 94% | 1046 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | orchestrator | 16 | — | 66% | 1216 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 1 | — | 0% | 251 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 2 | — | 0% | 250 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 4 | — | 38% | 265 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 8 | — | 62% | 290 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 16 | — | 62% | 362 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 32 | — | 60% | 527 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 64 | — | 59% | 955 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 128 | — | 60% | 1902 / — | — / — | — | — |
| google/gemma-4-12B-it | google-gemma-4-12b-it | hermes | 256 | — | 59% | 8264 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 1 | — | 100% | 98 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 2 | — | 100% | 103 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 4 | — | 100% | 105 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 8 | — | 100% | 112 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 16 | — | 81% | 136 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | chat_agent | 32 | — | 81% | 160 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 1 | — | 100% | 100 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 2 | — | 100% | 102 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 4 | — | 100% | 96 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 8 | — | 100% | 116 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 16 | — | 100% | 137 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | coding_agent | 32 | — | 100% | 205 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 1 | — | 0% | 78 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 2 | — | 50% | 1166 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 4 | — | 38% | 113 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 8 | — | 44% | 115 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 16 | — | 41% | 177 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | orchestrator | 32 | — | 23% | 272 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | hermes | 1 | — | 100% | 100 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | hermes | 2 | — | 100% | 100 / — | — / — | — | — |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | hermes | 4 | — | 67% | 104 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 1 | — | 100% | 91 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 2 | — | 100% | 93 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 4 | — | 100% | 96 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 8 | — | 100% | 103 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 16 | — | 81% | 190 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | chat_agent | 32 | — | 72% | 235 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 1 | — | 100% | 93 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 2 | — | 100% | 94 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 4 | — | 100% | 99 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 8 | — | 100% | 116 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 16 | — | 100% | 185 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | coding_agent | 32 | — | 100% | 269 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | orchestrator | 1 | — | 100% | 341 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | orchestrator | 2 | — | 100% | 306 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | orchestrator | 4 | — | 75% | 327 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | orchestrator | 8 | — | 88% | 338 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | orchestrator | 16 | — | 59% | 423 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 1 | — | 0% | 66 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 2 | — | 50% | 62 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 4 | — | 38% | 93 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 8 | — | 75% | 108 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 16 | — | 62% | 178 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 32 | — | 63% | 205 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 64 | — | 59% | 328 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 128 | — | 61% | 914 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | hermes | 256 | — | 60% | 4128 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | coding_agent | 1 | — | 100% | 132 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | coding_agent | 4 | — | 100% | 196 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | coding_agent | 8 | — | 100% | 195 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | orchestrator | 1 | — | 100% | 382 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | orchestrator | 4 | — | 75% | 457 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | orchestrator | 8 | — | 88% | 490 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | hermes | 1 | — | 100% | 67 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | hermes | 4 | — | 88% | 82 / — | — / — | — | — |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | hermes | 8 | — | 88% | 104 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 1 | — | 100% | 316 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 2 | — | 100% | 315 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 4 | — | 100% | 304 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 8 | — | 100% | 311 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 16 | — | 88% | 394 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | chat_agent | 32 | — | 81% | 431 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 1 | — | 100% | 305 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 2 | — | 100% | 306 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 4 | — | 100% | 321 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 8 | — | 100% | 356 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 16 | — | 100% | 434 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | coding_agent | 32 | — | 100% | 584 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | orchestrator | 1 | — | 100% | 1280 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | orchestrator | 2 | — | 100% | 1332 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | orchestrator | 4 | — | 75% | 1342 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | orchestrator | 8 | — | 88% | 1357 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | orchestrator | 16 | — | 59% | 1565 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 1 | — | 0% | 294 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 2 | — | 0% | 290 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 4 | — | 38% | 304 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 8 | — | 62% | 313 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 16 | — | 62% | 339 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 32 | — | 60% | 450 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 64 | — | 61% | 745 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 128 | — | 60% | 2087 / — | — / — | — | — |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | hermes | 256 | — | 60% | 10619 / — | — / — | — | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | chat_agent | 1 | — | 100% | 809 / — | — / — | 140.0 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | chat_agent | 2 | — | 100% | 821 / — | — / — | 94.8 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | chat_agent | 4 | — | 100% | 1808 / — | — / — | 111.4 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | chat_agent | 8 | — | 88% | 2254 / — | — / — | 90.1 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | chat_agent | 16 | — | 100% | 3785 / — | — / — | 98.8 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 1 | — | 100% | 1705 / — | — / — | 216.1 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 2 | — | 100% | 1350 / — | — / — | 152.2 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 4 | — | 100% | 3037 / — | — / — | 156.4 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 8 | — | 100% | 4457 / — | — / — | 135.5 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 16 | — | 100% | 3562 / — | — / — | 75.1 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | coding_agent | 32 | — | 100% | 4741 / — | — / — | 60.0 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | orchestrator | 1 | — | 0% | 0 / — | — / — | — | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | hermes | 1 | — | 100% | 1344 / — | — / — | 124.3 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | hermes | 2 | — | 50% | 1059 / — | — / — | 127.2 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | chat_agent | 1 | — | 100% | 7455 / — | — / — | 1606.9 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | chat_agent | 2 | — | 100% | 8668 / — | — / — | 590.8 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | chat_agent | 4 | — | 100% | 14072 / — | — / — | 541.2 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | chat_agent | 8 | — | 100% | 19028 / — | — / — | 425.7 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | chat_agent | 16 | — | 100% | 26383 / — | — / — | 749.9 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 1 | — | 100% | 6184 / — | — / — | 997.8 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 2 | — | 100% | 7825 / — | — / — | 1161.2 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 4 | — | 100% | 11035 / — | — / — | 648.8 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 8 | — | 100% | 18463 / — | — / — | 805.0 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 16 | — | 100% | 23006 / — | — / — | 519.9 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | coding_agent | 32 | — | 100% | 35656 / — | — / — | 422.6 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | orchestrator | 1 | — | 0% | 0 / — | — / — | — | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | hermes | 1 | — | 100% | 4283 / — | — / — | 165.1 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | hermes | 2 | — | 100% | 3022 / — | — / — | 405.9 | — |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | hermes | 4 | — | 100% | 8109 / — | — / — | 288.7 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 1 | — | 100% | 61406 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 2 | — | 100% | 68857 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 4 | — | 100% | 67469 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 8 | — | 100% | 68304 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 16 | — | 94% | 66070 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | chat_agent | 32 | — | 91% | 78960 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | coding_agent | 1 | — | 100% | 42284 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | coding_agent | 2 | — | 50% | 123455 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 1 | — | 0% | 83352 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 2 | — | 50% | 7921 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 4 | — | 62% | 142325 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 8 | — | 69% | 133261 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 16 | — | 59% | 103874 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | orchestrator | 32 | — | 31% | 136635 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | hermes | 1 | — | 100% | 25721 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | hermes | 2 | — | 50% | 42290 / — | — / — | — | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 1 | — | 0% | 186 / — | — / — | 12.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 2 | — | 50% | 234 / — | — / — | 12.0 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 4 | — | 75% | 354 / — | — / — | 11.5 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 8 | — | 75% | 462 / — | — / — | 11.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 16 | — | 81% | 1321 / — | — / — | 10.7 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | chat_agent | 32 | — | 81% | 2551 / — | — / — | 8.8 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 1 | — | 100% | 183 / — | — / — | 12.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 2 | — | 100% | 245 / — | — / — | 12.0 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 4 | — | 100% | 407 / — | — / — | 11.6 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 8 | — | 100% | 620 / — | — / — | 11.1 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 16 | — | 100% | 979 / — | — / — | 10.1 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | coding_agent | 32 | — | 100% | 1804 / — | — / — | 8.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 1 | — | 0% | 427 / — | — / — | 12.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 2 | — | 50% | 748 / — | — / — | 12.8 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 4 | — | 50% | 1753 / — | — / — | 12.4 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 8 | — | 69% | 2935 / — | — / — | 12.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 16 | — | 53% | 5236 / — | — / — | 11.6 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | orchestrator | 32 | — | 36% | 10615 / — | — / — | 9.6 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 1 | — | 100% | 182 / — | — / — | 12.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 2 | — | 100% | 190 / — | — / — | 11.9 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 4 | — | 75% | 661 / — | — / — | 11.6 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 8 | — | 94% | 1332 / — | — / — | 11.8 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 16 | — | 71% | 2878 / — | — / — | 11.3 | — |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | hermes | 32 | — | 65% | 5767 / — | — / — | 9.7 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 1 | — | 100% | 14461 / — | — / — | 2555.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 2 | — | 100% | 9372 / — | — / — | 596.4 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 4 | — | 100% | 20932 / — | — / — | 806.1 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 8 | — | 100% | 27656 / — | — / — | 815.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 16 | — | 84% | 38971 / — | — / — | 393.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | chat_agent | 32 | — | 81% | 49120 / — | — / — | 270.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 1 | — | 0% | 222288 / — | — / — | 73.7 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 2 | — | 100% | 6099 / — | — / — | 1380.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 4 | — | 75% | 27347 / — | — / — | 1047.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 8 | — | 100% | 26620 / — | — / — | 1207.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 16 | — | 94% | 49336 / — | — / — | 837.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | coding_agent | 32 | — | 91% | 68434 / — | — / — | 533.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 1 | — | 0% | 15204 / — | — / — | 2021.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 2 | — | 50% | 1852 / — | — / — | 1958.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 4 | — | 38% | 22501 / — | — / — | 696.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 8 | — | 56% | 41318 / — | — / — | 1446.2 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 16 | — | 47% | 48200 / — | — / — | 845.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | orchestrator | 32 | — | 33% | 57252 / — | — / — | 624.7 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 1 | — | 100% | 5051 / — | — / — | 360.8 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 2 | — | 100% | 6250 / — | — / — | 448.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 4 | — | 75% | 8614 / — | — / — | 502.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 8 | — | 81% | 20828 / — | — / — | 895.9 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 16 | — | 71% | 19350 / — | — / — | 668.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | hermes | 32 | — | 60% | 34729 / — | — / — | 268.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | coding_agent | 1 | — | 100% | 6261 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | coding_agent | 4 | — | 75% | 26720 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | coding_agent | 8 | — | 88% | 34205 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | orchestrator | 1 | — | 0% | 22984 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | orchestrator | 4 | — | 62% | 26853 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | orchestrator | 8 | — | 69% | 40348 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | hermes | 1 | — | 100% | 4547 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | hermes | 4 | — | 75% | 8773 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | hermes | 8 | — | 62% | 20872 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | coding_agent | 1 | — | 100% | 67 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | coding_agent | 4 | — | 100% | 176 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | coding_agent | 8 | — | 100% | 250 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | orchestrator | 1 | — | 0% | 199 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | orchestrator | 4 | — | 62% | 390 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | orchestrator | 8 | — | 69% | 753 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | hermes | 1 | — | 100% | 52 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | hermes | 4 | — | 100% | 236 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | hermes | 8 | — | 81% | 332 / — | — / — | — | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 1 | — | 0% | 60 / — | — / — | 76.0 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 2 | — | 50% | 64 / — | — / — | 63.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 4 | — | 75% | 139 / — | — / — | 53.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 8 | — | 75% | 200 / — | — / — | 40.9 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 16 | — | 88% | 377 / — | — / — | 29.1 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 32 | — | 78% | 641 / — | — / — | 19.7 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 1 | — | 100% | 70 / — | — / — | 76.2 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 2 | — | 100% | 69 / — | — / — | 61.8 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 4 | — | 100% | 170 / — | — / — | 51.2 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 8 | — | 100% | 246 / — | — / — | 40.4 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 16 | — | 100% | 297 / — | — / — | 31.2 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 32 | — | 99% | 514 / — | — / — | 21.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 1 | — | 100% | 300 / — | — / — | 90.1 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 2 | — | 100% | 396 / — | — / — | 69.6 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 4 | — | 88% | 535 / — | — / — | 53.1 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 8 | — | 69% | 684 / — | — / — | 38.5 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 1 | — | 100% | 53 / — | — / — | 76.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 2 | — | 100% | 53 / — | — / — | 65.3 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 4 | — | 75% | 248 / — | — / — | 52.7 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 8 | — | 81% | 332 / — | — / — | 38.4 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 16 | — | 77% | 555 / — | — / — | 32.2 | — |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-nothink | hermes | 32 | — | 65% | 1100 / — | — / — | 22.2 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | chat_agent | 1 | — | 100% | 280 / — | — / — | 17.6 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | chat_agent | 2 | — | 100% | 273 / — | — / — | 16.1 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | chat_agent | 4 | — | 80% | 366 / — | — / — | 11.7 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | chat_agent | 8 | — | 70% | 382 / — | — / — | 9.3 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | chat_agent | 16 | — | 75% | 402 / — | — / — | 6.3 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 1 | — | 100% | 305 / — | — / — | 17.2 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 2 | — | 100% | 331 / — | — / — | 15.9 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 4 | — | 100% | 372 / — | — / — | 12.5 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 8 | — | 88% | 455 / — | — / — | 9.6 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 16 | — | 100% | 477 / — | — / — | 7.2 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | coding_agent | 32 | — | 94% | 7624 / — | — / — | 5.7 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | orchestrator | 1 | — | 0% | 0 / — | — / — | — | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | hermes | 1 | — | 100% | 215 / — | — / — | 17.4 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | hermes | 2 | — | 100% | 226 / — | — / — | 16.0 | — |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | hermes | 4 | — | 73% | 242 / — | — / — | 11.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 1 | — | 100% | 14803 / — | — / — | 2396.0 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 2 | — | 100% | 9098 / — | — / — | 657.8 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 4 | — | 100% | 22324 / — | — / — | 530.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 8 | — | 100% | 27053 / — | — / — | 511.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 16 | — | 88% | 47877 / — | — / — | 460.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | chat_agent | 32 | — | 84% | 43003 / — | — / — | 235.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 1 | — | 0% | 243702 / — | — / — | 67.2 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 2 | — | 50% | 13271 / — | — / — | 560.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 4 | — | 75% | 219173 / — | — / — | 3650.9 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 8 | — | 88% | 31026 / — | — / — | 924.3 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 16 | — | 94% | 54682 / — | — / — | 691.5 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | coding_agent | 32 | — | 94% | 74106 / — | — / — | 516.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 1 | — | 0% | 26288 / — | — / — | 3680.1 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 2 | — | 50% | 1807 / — | — / — | 3188.0 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 4 | — | 62% | 33214 / — | — / — | 1759.6 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 8 | — | 69% | 56178 / — | — / — | 2083.3 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 16 | — | 47% | 54745 / — | — / — | 839.0 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | orchestrator | 32 | — | 31% | 67454 / — | — / — | 658.1 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | hermes | 1 | — | 100% | 5874 / — | — / — | 359.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | hermes | 2 | — | 100% | 7104 / — | — / — | 355.1 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | hermes | 4 | — | 75% | 9948 / — | — / — | 493.1 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | hermes | 8 | — | 62% | 16571 / — | — / — | 623.0 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 1 | — | 0% | 67 / — | — / — | 68.8 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 2 | — | 50% | 71 / — | — / — | 59.2 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 4 | — | 75% | 147 / — | — / — | 48.5 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 8 | — | 75% | 185 / — | — / — | 37.3 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 16 | — | 75% | 351 / — | — / — | 26.8 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | chat_agent | 32 | — | 81% | 604 / — | — / — | 17.9 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 1 | — | 100% | 74 / — | — / — | 68.8 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 2 | — | 100% | 75 / — | — / — | 56.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 4 | — | 100% | 155 / — | — / — | 46.9 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 8 | — | 100% | 205 / — | — / — | 37.6 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 16 | — | 95% | 284 / — | — / — | 28.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | coding_agent | 32 | — | 98% | 499 / — | — / — | 19.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 1 | — | 100% | 260 / — | — / — | 82.0 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 2 | — | 100% | 314 / — | — / — | 64.2 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 4 | — | 88% | 466 / — | — / — | 48.1 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 8 | — | 94% | 709 / — | — / — | 37.5 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | orchestrator | 16 | — | 66% | 1100 / — | — / — | 31.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 1 | — | 100% | 60 / — | — / — | 69.4 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 2 | — | 100% | 58 / — | — / — | 59.5 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 4 | — | 100% | 204 / — | — / — | 47.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 8 | — | 81% | 314 / — | — / — | 36.9 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 16 | — | 71% | 608 / — | — / — | 28.7 | — |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4-nothink | hermes | 32 | — | 66% | 1109 / — | — / — | 19.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | chat_agent | 1 | — | 100% | 4241 / — | — / — | 33.0 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | chat_agent | 2 | — | 50% | 4228 / — | — / — | 24.3 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 1 | — | 100% | 10421 / — | — / — | 45.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 2 | — | 100% | 9593 / — | — / — | 48.8 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 4 | — | 100% | 16649 / — | — / — | 46.0 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 8 | — | 100% | 12792 / — | — / — | 59.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 16 | — | 100% | 15473 / — | — / — | 39.6 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | coding_agent | 32 | — | 98% | 22262 / — | — / — | 34.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 1 | — | 0% | 124894 / — | — / — | 209.6 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 2 | — | 50% | 7933 / — | — / — | 137.7 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 4 | — | 50% | 30991 / — | — / — | 184.1 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 8 | — | 69% | 35388 / — | — / — | 160.7 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 16 | — | 47% | 37416 / — | — / — | 131.4 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | orchestrator | 32 | — | 34% | 44331 / — | — / — | 98.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 1 | — | 100% | 8980 / — | — / — | 39.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 2 | — | 100% | 7640 / — | — / — | 34.4 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 4 | — | 75% | 9724 / — | — / — | 40.1 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 8 | — | 75% | 9759 / — | — / — | 55.6 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 16 | — | 71% | 14507 / — | — / — | 53.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | hermes | 32 | — | 63% | 20620 / — | — / — | 52.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | coding_agent | 1 | — | 100% | 10961 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | coding_agent | 4 | — | 100% | 17129 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | coding_agent | 8 | — | 100% | 14597 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | orchestrator | 1 | — | 0% | 75344 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | orchestrator | 4 | — | 25% | 27586 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | orchestrator | 8 | — | 62% | 30029 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | hermes | 1 | — | 100% | 7282 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | hermes | 4 | — | 75% | 9734 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | hermes | 8 | — | 62% | 9063 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | coding_agent | 1 | — | 100% | 198 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | coding_agent | 4 | — | 100% | 249 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | coding_agent | 8 | — | 100% | 336 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | orchestrator | 1 | — | 0% | 194 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | orchestrator | 4 | — | 38% | 754 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | orchestrator | 8 | — | 56% | 1092 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | hermes | 1 | — | 100% | 192 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | hermes | 4 | — | 88% | 341 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | hermes | 8 | — | 81% | 650 / — | — / — | — | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | chat_agent | 1 | — | 100% | 224 / — | — / — | 11.1 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | chat_agent | 2 | — | 100% | 205 / — | — / — | 10.9 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | chat_agent | 4 | — | 100% | 251 / — | — / — | 10.7 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | chat_agent | 8 | — | 100% | 288 / — | — / — | 10.3 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | chat_agent | 16 | — | 69% | 671 / — | — / — | 9.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 1 | — | 100% | 197 / — | — / — | 11.1 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 2 | — | 100% | 210 / — | — / — | 10.9 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 4 | — | 100% | 245 / — | — / — | 10.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 8 | — | 100% | 333 / — | — / — | 10.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 16 | — | 100% | 515 / — | — / — | 9.3 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | coding_agent | 32 | — | 100% | 837 / — | — / — | 7.8 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 1 | — | 0% | 195 / — | — / — | 11.1 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 2 | — | 50% | 366 / — | — / — | 11.6 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 4 | — | 88% | 1354 / — | — / — | 11.4 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 8 | — | 69% | 1848 / — | — / — | 11.4 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 16 | — | 59% | 3227 / — | — / — | 10.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | orchestrator | 32 | — | 34% | 6914 / — | — / — | 8.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 1 | — | 100% | 193 / — | — / — | 11.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 2 | — | 100% | 203 / — | — / — | 10.9 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 4 | — | 75% | 342 / — | — / — | 10.7 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 8 | — | 88% | 640 / — | — / — | 10.5 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 16 | — | 74% | 1470 / — | — / — | 10.0 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | hermes | 32 | — | 65% | 3217 / — | — / — | 8.7 | — |
