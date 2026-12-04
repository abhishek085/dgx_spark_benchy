# dgx_spark_benchy — detailed leaderboard

_generated from `results/spark_bench_plus.csv`, 591 (model, profile, concurrency) rows across 23 models_

*A companion to [LEADERBOARD.md](LEADERBOARD.md), not a replacement -- that one answers "which model should I pick" with composite scores; this one answers "exactly how was that number produced." See [METHODOLOGY.md](../METHODOLOGY.md) for how everything here is measured.*

## Server configuration

*Exactly how each model was launched -- vLLM build, the configured context ceiling, and the literal serve command. One row per model; unlike the detail table below, this doesn't vary by concurrency.*

| model | label | server version | context length | load time |
|---|---|---|---:|---:|
| google/gemma-4-12B-it | google-gemma-4-12b-it | — | — | 292s |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | — | — | 251s |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | — | — | 181s |
| RedHatAI/Muse-Glimmer-30B-NVFP4* | muse-glimmer-30b-nvfp4 | — | — | 282s |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | — | — | 201s |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | — | — | 292s |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4-boosted | — | — | 352s |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | — | — | 735s |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | — | — | 231s |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | 0.26.1rc1.dev668+g3ee2df303 | 64K tokens | 181s |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | — | — | 131s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | — | — | 121s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted | — | — | 332s |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | — | — | 121s |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | — | — | 925s |
| prism-ml/Ternary-Bonsai-2-9B-gguf* | prism-ml-ternary-bonsai-2-9b-gguf | llama.cpp 0.2.0-dev (build 1, commit 23f6463) | 256K tokens | 5s |
| Qwen/Qwen4-35B-A3B-FP8* | qwen-qwen4-35b-a3b-fp8 | 0.1.dev26393+gf247de72b | 256K tokens | 151s |
| RecursiveSI/flint* | recursivesi-flint | SGLang 0.5.17 + flint_sglang 0.1.4 | 128K tokens | 592s |
| thinkingmachines/Inkling-2-Mini* | thinkingmachines-inkling-2-mini | 0.34.1rc1.dev319+g70b67cf80 | 256K tokens | 366s |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | — | — | 221s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | — | — | 364s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted | — | — | 141s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-boosted-nothink | — | — | 141s |

\* comes with a caveat -- served through a different engine than vLLM (llama.cpp / SGLang), served with non-default vLLM settings from the model's own official recipe (e.g. speculative decoding), or a known parser gap. The exact reason for each is in the Overall leaderboard footnotes and METHODOLOGY.md.

<details><summary>Full serve command per model</summary>

**nvidia-nvidia-nemotron-35-bolt-e4b-bf16**
```
vllm serve nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 --host 0.0.0.0 --port 8000 --served-model-name nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 --tensor-parallel-size 1 --trust-remote-code --gpu-memory-utilization 0.9 --max-model-len 65536 --max-num-seqs 64 --max-num-batched-tokens 16384 --enable-chunked-prefill --enable-prefix-caching --tool-call-parser gemma4 --reasoning-parser gemma4 --enable-auto-tool-choice --limit-mm-per-prompt '{"image":0,"video":0,"audio":0}'
```

**prism-ml-ternary-bonsai-2-9b-gguf**
```
/home/admin/llm-workspace/external/prism/src/build/bin/llama-server -m <hf-cache>/Ternary-Bonsai-2-9B-PQ2_0.gguf --alias prism-ml/Ternary-Bonsai-2-9B-gguf --host 0.0.0.0 --port 8011 -ngl 99 -fa on --jinja -np 32 -c 524288 --kv-unified
```

**qwen-qwen4-35b-a3b-fp8**
```
VLLM_USE_RUST_FRONTEND=1 VLLM_ENGINE_READY_TIMEOUT_S=1800 vllm serve Qwen/Qwen4-35B-A3B-FP8 --host 0.0.0.0 --port 8000 --served-model-name Qwen/Qwen4-35B-A3B-FP8 --tensor-parallel-size 1 --trust-remote-code --gpu-memory-utilization 0.75 --max-model-len 262144 --max-num-seqs 64 --max-num-batched-tokens 16384 --enable-chunked-prefill --enable-prefix-caching --disable-flashinfer-autotune --attention-config.indexer_kv_dtype fp8 --kv-cache-dtype fp8 --reasoning-parser qwen4 --tool-call-parser qwen4 --enable-auto-tool-choice --speculative-config '{"method":"mtp","num_speculative_tokens":3,"index_share_for_mtp_iteration":true}'
```

**recursivesi-flint**
```
SGLANG_EXTERNAL_MODEL_PACKAGE=flint_sglang python3 -m sglang.launch_server --model-path /flintrepo/snapshots/2a247be0c0aec895ccb0ac7ca92229ec6df37288  --served-model-name RecursiveSI/flint --host 0.0.0.0 --port 30000 --tp-size 1  --attention-backend triton --moe-runner-backend triton --enable-fp32-lm-head  --context-length 131072 --chunked-prefill-size 4096 --swa-full-tokens-ratio 0.4  --mem-fraction-static 0.85 --max-running-requests 32  --tool-call-parser flint --reasoning-parser flint --grammar-backend flint "$@"
```

**thinkingmachines-inkling-2-mini**
```
vllm serve thinkingmachines/Inkling-2-Mini --host 0.0.0.0 --port 8000 --served-model-name thinkingmachines/Inkling-2-Mini --tensor-parallel-size 1 --trust-remote-code --gpu-memory-utilization 0.9 --max-model-len 262144 --max-num-seqs 16 --max-num-batched-tokens 16384 --enable-chunked-prefill --enable-prefix-caching --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice --speculative-config '{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}'
```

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
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 1 | 16384 | 100% | 619 / 619 | 18 / 18 | 56.2 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 2 | 16384 | 100% | 727 / 2671 | 14 / 24 | 56.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 4 | 16384 | 100% | 5176 / 22525 | 25 / 34 | 53.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 8 | 16384 | 90% | 5395 / 28443 | 29 / 56 | 42.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 16 | 16384 | 79% | 9250 / 41395 | 35 / 68 | 39.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | chat_agent | 32 | 16384 | 88% | 14446 / 46574 | 49 / 92 | 42.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 1 | 16384 | 100% | 762 / 762 | 13 / 13 | 75.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 2 | 16384 | 100% | 901 / 1589 | 14 / 17 | 66.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 4 | 16384 | 100% | 5343 / 8567 | 21 / 28 | 93.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 8 | 16384 | 100% | 4032 / 8130 | 22 / 44 | 60.2 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 16 | 16384 | 100% | 1347 / 7306 | 49 / 54 | 29.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | coding_agent | 32 | 16384 | 100% | 2922 / 14166 | 58 / 72 | 34.5 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 1 | 16384 | 0% | 2861 / 2861 | 10 / 10 | 103.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 2 | 16384 | 50% | 2229 / 3266 | 10 / 32 | 64.5 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 4 | 16384 | 38% | 8746 / 22176 | 13 / 40 | 83.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 8 | 16384 | 44% | 5186 / 15430 | 19 / 56 | 70.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 16 | 16384 | 41% | 8931 / 18088 | 21 / 70 | 41.1 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | orchestrator | 32 | 16384 | 27% | 10928 / 27458 | 32 / 108 | 39.6 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 1 | 16384 | 0% | 2748 / 2748 | 16 / 16 | 64.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 2 | 16384 | 0% | 2138 / 2936 | 21 / 24 | 44.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 4 | 16384 | 50% | 3674 / 4296 | 21 / 24 | 51.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 8 | 16384 | 50% | 8248 / 19804 | 26 / 42 | 59.9 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 16 | 16384 | 44% | 11974 / 22218 | 28 / 71 | 37.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 32 | 16384 | 51% | 14524 / 37087 | 46 / 105 | 31.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 64 | 16384 | 51% | 30973 / 71259 | 47 / 255 | 46.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 128 | 16384 | 52% | 60132 / 131241 | 46 / 89 | 35.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8 | hermes | 256 | 16384 | 50% | 138606 / 272516 | 44 / 79 | 43.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 1 | 16384 | 100% | 194 / 194 | 30 / 30 | 32.9 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 2 | 16384 | 100% | 212 / 213 | 28 / 35 | 32.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 4 | 16384 | 100% | 253 / 254 | 40 / 59 | 27.5 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 8 | 16384 | 100% | 282 / 284 | 60 / 74 | 20.2 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 16 | 16384 | 81% | 415 / 417 | 65 / 92 | 15.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | chat_agent | 32 | 16384 | 81% | 561 / 3425 | 94 / 130 | 11.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 1 | 16384 | 100% | 212 / 212 | 21 / 21 | 47.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 2 | 16384 | 100% | 228 / 229 | 22 / 25 | 42.9 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 4 | 16384 | 100% | 256 / 256 | 33 / 36 | 33.2 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 8 | 16384 | 100% | 297 / 298 | 41 / 45 | 25.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 16 | 16384 | 100% | 381 / 384 | 51 / 63 | 19.2 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | coding_agent | 32 | 16384 | 100% | 530 / 2597 | 68 / 76 | 14.8 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 1 | 16384 | 0% | 219 / 219 | 24 / 24 | 41.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 2 | 16384 | 50% | 304 / 1905 | 27 / 32 | 34.3 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 4 | 16384 | 50% | 348 / 2548 | 40 / 43 | 27.8 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 8 | 16384 | 88% | 3061 / 3328 | 56 / 57 | 20.8 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 16 | 16384 | 38% | 761 / 4549 | 69 / 92 | 15.1 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | orchestrator | 32 | 16384 | 38% | 1271 / 11773 | 85 / 135 | 11.7 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | hermes | 1 | 16384 | 100% | 194 / 194 | 23 / 23 | 42.8 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | hermes | 2 | 16384 | 100% | 193 / 194 | 26 / 27 | 37.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | hermes | 4 | 16384 | 75% | 306 / 307 | 35 / 36 | 29.0 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | hermes | 8 | 16384 | 81% | 412 / 414 | 51 / 54 | 21.4 | — |
| Qwen/Qwen4-35B-A3B-FP8 | qwen-qwen4-35b-a3b-fp8-nothink | hermes | 16 | 16384 | 66% | 613 / 616 | 66 / 74 | 17.0 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 1 | 16384 | 100% | 1508 / 1508 | 14 / 14 | 69.0 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 2 | 16384 | 100% | 1711 / 15189 | 17 / 18 | 58.7 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 4 | 16384 | 100% | 9439 / 24743 | 24 / 28 | 67.3 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 8 | 16384 | 100% | 19744 / 41824 | 20 / 32 | 106.2 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 16 | 16384 | 91% | 24226 / 43823 | 24 / 62 | 79.2 | — |
| RecursiveSI/flint | recursivesi-flint | chat_agent | 32 | 16384 | 78% | 44096 / 108266 | 31 / 68 | 44.2 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 1 | 16384 | 100% | 5973 / 5973 | 7 / 7 | 140.2 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 2 | 16384 | 100% | 5951 / 7586 | 9 / 12 | 97.6 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 4 | 16384 | 100% | 8559 / 11636 | 18 / 33 | 83.3 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 8 | 16384 | 100% | 7625 / 17076 | 19 / 43 | 81.9 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 16 | 16384 | 100% | 12908 / 25157 | 32 / 51 | 63.4 | — |
| RecursiveSI/flint | recursivesi-flint | coding_agent | 32 | 16384 | 99% | 18141 / 38135 | 38 / 78 | 44.6 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 1 | 16384 | 0% | 8410 / 8410 | 6 / 6 | 166.7 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 2 | 16384 | 100% | 2470 / 28364 | 1 / 18 | 492.8 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 4 | 16384 | 62% | 17715 / 28853 | 11 / 20 | 164.4 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 8 | 16384 | 81% | 6214 / 28355 | 28 / 43 | 102.7 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 16 | 16384 | 59% | 12709 / 60645 | 23 / 60 | 128.0 | — |
| RecursiveSI/flint | recursivesi-flint | orchestrator | 32 | 16384 | 47% | 12257 / 69250 | 35 / 81 | 124.1 | — |
| RecursiveSI/flint | recursivesi-flint | hermes | 1 | 16384 | 100% | 16268 / 16268 | 9 / 9 | 109.6 | — |
| RecursiveSI/flint | recursivesi-flint | hermes | 2 | 16384 | 100% | 17686 / 18671 | 19 / 21 | 50.2 | — |
| RecursiveSI/flint | recursivesi-flint | hermes | 4 | 16384 | 75% | 18646 / 23028 | 18 / 21 | 65.0 | — |
| RecursiveSI/flint | recursivesi-flint | hermes | 8 | 16384 | 81% | 25593 / 34510 | 13 / 21 | 90.8 | — |
| RecursiveSI/flint | recursivesi-flint | hermes | 16 | 16384 | 65% | 37452 / 50708 | 20 / 40 | 86.3 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 1 | 16384 | 100% | 1564 / 1564 | 14 / 14 | 74.0 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 2 | 16384 | 100% | 1634 / 7934 | 17 / 21 | 53.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 4 | 16384 | 100% | 19993 / 47338 | 21 / 22 | 101.5 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 8 | 16384 | 100% | 23794 / 33114 | 29 / 44 | 99.9 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 16 | 16384 | 91% | 24368 / 60016 | 27 / 54 | 62.7 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | chat_agent | 32 | 16384 | 91% | 45825 / 93333 | 26 / 69 | 55.2 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 1 | 16384 | 100% | 3151 / 3151 | 12 / 12 | 86.8 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 2 | 16384 | 100% | 3782 / 19087 | 3 / 13 | 198.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 4 | 16384 | 100% | 7508 / 16719 | 15 / 27 | 106.7 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 8 | 16384 | 100% | 8010 / 17948 | 21 / 41 | 84.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 16 | 16384 | 100% | 9063 / 34119 | 38 / 56 | 81.1 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | coding_agent | 32 | 16384 | 99% | 14380 / 34194 | 42 / 79 | 37.9 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | orchestrator | 1 | 16384 | 100% | 30936 / 30936 | 1 / 1 | 1045.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | orchestrator | 2 | 16384 | 50% | 2169 / 13834 | 4 / 18 | 144.5 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 1 | 16384 | 100% | 15961 / 15961 | 17 / 17 | 58.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 2 | 16384 | 100% | 21884 / 24018 | 17 / 18 | 56.7 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 4 | 16384 | 75% | 23949 / 24720 | 20 / 22 | 61.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 8 | 16384 | 75% | 14453 / 33647 | 19 / 34 | 63.6 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 16 | 16384 | 74% | 27382 / 49866 | 28 / 46 | 114.4 | — |
| RecursiveSI/flint | recursivesi-flint-nothink | hermes | 32 | 16384 | 59% | 30865 / 113554 | 32 / 67 | 105.7 | — |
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
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 1 | 16384 | 100% | 99 / 99 | 51 / 51 | 19.5 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 2 | 16384 | 100% | 100 / 100 | 43 / 51 | 21.4 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 4 | 16384 | 100% | 104 / 104 | 43 / 48 | 22.6 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 8 | 16384 | 100% | 107 / 110 | 44 / 48 | 22.8 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 16 | 16384 | 94% | 139 / 448 | 44 / 45 | 25.0 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | chat_agent | 32 | 16384 | 94% | 174 / 514 | 45 / 48 | 24.0 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 1 | 16384 | 100% | 102 / 102 | 51 / 51 | 19.5 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 2 | 16384 | 100% | 101 / 101 | 43 / 45 | 22.6 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 4 | 16384 | 100% | 104 / 105 | 43 / 47 | 22.7 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 8 | 16384 | 100% | 120 / 122 | 44 / 47 | 22.8 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 16 | 16384 | 100% | 134 / 137 | 44 / 45 | 22.4 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | coding_agent | 32 | 16384 | 100% | 206 / 212 | 47 / 49 | 21.1 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 1 | 16384 | 0% | 91 / 91 | 52 / 52 | 19.4 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 2 | 16384 | 50% | 813 / 1115 | 38 / 43 | 24.7 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 4 | 16384 | 88% | 411 / 411 | 36 / 48 | 26.7 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 8 | 16384 | 81% | 416 / 418 | 36 / 48 | 27.1 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 16 | 16384 | 59% | 485 / 488 | 36 / 45 | 28.3 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | orchestrator | 32 | 16384 | 39% | 597 / 603 | 37 / 48 | 27.1 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | hermes | 1 | 16384 | 100% | 102 / 102 | 51 / 51 | 19.5 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | hermes | 2 | 16384 | 100% | 99 / 100 | 43 / 45 | 22.7 | — |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | hermes | 4 | 16384 | 67% | 103 / 105 | 43 / 44 | 23.1 | — |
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
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 1 | 16384 | 100% | 23490 / 23490 | 17 / 17 | 60.2 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 2 | 16384 | 100% | 8228 / 23276 | 0 / 2 | 3227.6 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 4 | 16384 | 100% | 9677 / 17675 | 2 / 4 | 935.6 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 8 | 16384 | 100% | 22102 / 24211 | 2 / 20 | 1028.5 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 16 | 16384 | 75% | 35700 / 57000 | 3 / 15 | 1460.5 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | chat_agent | 32 | 16384 | 72% | 54797 / 448227 | 5 / 27 | 665.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 1 | 16384 | 100% | 21650 / 21650 | 0 / 0 | 3793.3 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 2 | 16384 | 100% | 8702 / 28958 | 0 / 1 | 2394.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 4 | 16384 | 100% | 20634 / 38857 | 1 / 1 | 2323.8 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 8 | 16384 | 100% | 16699 / 52408 | 1 / 2 | 2031.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 16 | 16384 | 100% | 37818 / 74136 | 1 / 3 | 1513.8 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | coding_agent | 32 | 16384 | 95% | 75366 / 130871 | 2 / 6 | 809.5 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 1 | 16384 | 0% | 3574 / 3574 | 2 / 2 | 611.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 2 | 16384 | 50% | 1343 / 3282 | 2 / 5 | 401.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 4 | 16384 | 62% | 5881 / 8022 | 3 / 6 | 509.1 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 8 | 16384 | 69% | 6010 / 11369 | 4 / 9 | 426.2 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 16 | 16384 | 47% | 13919 / 20163 | 4 / 15 | 359.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | orchestrator | 32 | 16384 | 28% | 20891 / 32625 | 12 / 25 | 257.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | hermes | 1 | 16384 | 100% | 8795 / 8795 | 3 / 3 | 308.8 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | hermes | 2 | 16384 | 100% | 16169 / 18560 | 1 / 2 | 793.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | hermes | 4 | 16384 | 75% | 15797 / 21835 | 2 / 4 | 659.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | hermes | 8 | 16384 | 75% | 7881 / 22544 | 4 / 34 | 317.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | hermes | 16 | 16384 | 68% | 15218 / 33798 | 4 / 22 | 443.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 1 | 16384 | 0% | 1963 / 1963 | 12 / 12 | 84.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 2 | 16384 | 50% | 37 / 117 | 12 / 16 | 72.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 4 | 16384 | 75% | 312 / 314 | 16 / 19 | 66.8 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 8 | 16384 | 75% | 524 / 624 | 24 / 27 | 48.1 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 16 | 16384 | 75% | 1440 / 1891 | 38 / 53 | 31.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | chat_agent | 32 | 16384 | 88% | 2533 / 3076 | 56 / 86 | 20.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 1 | 16384 | 100% | 1056 / 1056 | 12 / 12 | 84.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 2 | 16384 | 100% | 65 / 109 | 12 / 14 | 75.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 4 | 16384 | 100% | 236 / 236 | 17 / 18 | 61.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 8 | 16384 | 100% | 627 / 628 | 24 / 26 | 44.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 16 | 16384 | 100% | 1179 / 1183 | 40 / 45 | 28.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | coding_agent | 32 | 16384 | 99% | 2386 / 2391 | 59 / 74 | 17.2 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | orchestrator | 1 | 16384 | 100% | 422 / 422 | 10 / 10 | 98.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | orchestrator | 2 | 16384 | 100% | 315 / 357 | 12 / 12 | 85.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | orchestrator | 4 | 16384 | 88% | 547 / 578 | 14 / 14 | 70.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | orchestrator | 8 | 16384 | 94% | 1302 / 1304 | 19 / 27 | 51.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | orchestrator | 16 | 16384 | 66% | 2500 / 2578 | 32 / 33 | 31.7 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | hermes | 1 | 16384 | 100% | 102 / 102 | 12 / 12 | 85.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | hermes | 2 | 16384 | 100% | 91 / 91 | 13 / 14 | 75.8 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | hermes | 4 | 16384 | 88% | 254 / 389 | 15 / 16 | 71.9 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | hermes | 8 | 16384 | 88% | 584 / 754 | 18 / 94 | 52.0 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | hermes | 16 | 16384 | 68% | 1388 / 1771 | 31 / 46 | 35.0 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | chat_agent | 1 | 16384 | 100% | 2994 / 2994 | 4 / 4 | 221.3 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | chat_agent | 2 | 16384 | 50% | 5115 / 5182 | 4 / 5 | 231.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 1 | 16384 | 100% | 5810 / 5810 | 1 / 1 | 896.1 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 2 | 16384 | 100% | 5474 / 6123 | 1 / 2 | 652.4 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 4 | 16384 | 100% | 6536 / 8448 | 2 / 3 | 499.2 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 8 | 16384 | 100% | 9727 / 21920 | 3 / 5 | 575.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 16 | 16384 | 100% | 15714 / 22066 | 4 / 6 | 330.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | coding_agent | 32 | 16384 | 100% | 19474 / 36827 | 4 / 7 | 285.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 1 | 16384 | 0% | 13657 / 13657 | 1 / 1 | 1256.4 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 2 | 16384 | 50% | 2294 / 10435 | 1 / 4 | 496.2 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 4 | 16384 | 38% | 20425 / 27426 | 4 / 29 | 231.0 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 8 | 16384 | 38% | 18009 / 30836 | 5 / 6 | 484.8 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 16 | 16384 | 31% | 33336 / 71966 | 5 / 8 | 369.7 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | orchestrator | 32 | 16384 | 25% | 42954 / 92901 | 6 / 15 | 400.0 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | hermes | 1 | 16384 | 100% | 5758 / 5758 | 16 / 16 | 62.6 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | hermes | 2 | 16384 | 100% | 5285 / 8914 | 19 / 24 | 47.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | hermes | 4 | 16384 | 75% | 13866 / 17809 | 18 / 23 | 226.7 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | hermes | 8 | 16384 | 69% | 15774 / 40863 | 8 / 44 | 254.8 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 1 | 16384 | 0% | 2375 / 2375 | 9 / 9 | 115.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 2 | 16384 | 50% | 1666 / 2385 | 11 / 18 | 74.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 4 | 16384 | 100% | 4563 / 8659 | 10 / 20 | 166.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 8 | 16384 | 88% | 4678 / 7697 | 12 / 20 | 186.8 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 16 | 16384 | 75% | 8256 / 17605 | 20 / 34 | 115.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | chat_agent | 32 | 16384 | 78% | 15916 / 27361 | 14 / 46 | 128.1 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 1 | 16384 | 100% | 2055 / 2055 | 3 / 3 | 387.0 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 2 | 16384 | 100% | 3562 / 6103 | 1 / 2 | 571.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 4 | 16384 | 100% | 4604 / 6518 | 5 / 6 | 271.3 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 8 | 16384 | 100% | 7763 / 11195 | 4 / 9 | 333.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 16 | 16384 | 100% | 11380 / 14506 | 5 / 11 | 220.3 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | coding_agent | 32 | 16384 | 100% | 13371 / 24966 | 6 / 10 | 217.1 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 1 | 16384 | 0% | 6786 / 6786 | 3 / 3 | 323.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 2 | 16384 | 50% | 1640 / 5460 | 3 / 5 | 253.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 4 | 16384 | 50% | 8429 / 14195 | 5 / 6 | 318.0 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 8 | 16384 | 50% | 8536 / 12912 | 7 / 9 | 202.6 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 16 | 16384 | 38% | 12856 / 17473 | 6 / 15 | 159.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | orchestrator | 32 | 16384 | 31% | 19884 / 32917 | 8 / 29 | 142.2 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | hermes | 1 | 16384 | 100% | 4021 / 4021 | 20 / 20 | 49.9 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | hermes | 2 | 16384 | 100% | 3734 / 6241 | 18 / 26 | 46.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | hermes | 4 | 16384 | 75% | 9388 / 12284 | 20 / 21 | 132.5 | — |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | hermes | 8 | 16384 | 62% | 10347 / 16625 | 6 / 96 | 125.5 | — |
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
