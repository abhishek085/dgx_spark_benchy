# DGX Spark Model Wiki

_by the Nokast community_

A plain-language guide to which models are actually worth running on a single NVIDIA DGX Spark (GB10, 128GB unified memory) — what each one is good at, what's still being tested, and what's coming next. Not a score table on its own — see [`results/LEADERBOARD.html`](LEADERBOARD.html) for the full numbers this page's writeups are drawn from, and the repo [README](../README.md) / [METHODOLOGY.md](../METHODOLOGY.md) for how they're measured.

## Want a model tested?

Open an issue on [the repo](https://github.com/abhishek085/dgx_spark_benchy/issues) with the Hugging Face repo ID and why you want it — or send a PR adding it to the `QUEUED_GROUPS` list in `model_wiki.py`, which is what actually drives the "coming soon" section below. A few things make a request more likely to get run soon: it should be loadable in vLLM (this project targets vLLM specifically — GGUF-only releases and SGLang-specific ones aren't supported yet), and it should actually fit a single box's 128GB unified memory at whatever quantization you're asking for. Older (pre-2026) models are lower priority but not refused outright — see the "checked and skipped" section for the current cutoff reasoning.

## Benchmarked on this box

### nvidia/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **Best model for:** Best at tool calling; Most concurrent agent sessions; Best for long documents; Best for structured/JSON output
- **Strongest graded domains:** long_context (100/100), restraint (100/100), safety (100/100)
- **LocalScore / Hermes Score:** 82.9 / 66.7
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 63 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Load time:** 121s
- **Under load:** peak 96% GPU utilization, 75°C, 81W
- **Tool calling:** works

### unsloth/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 83.7 / 49.1
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 58 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 221s
- **Under load:** peak 96% GPU utilization, 76°C, 80W
- **Tool calling:** works

### nvidia/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **LocalScore / Hermes Score:** 55.8 / 53.9
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** 8
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 332s
- **Under load:** peak 96% GPU utilization, 62°C, 45W
- **Tool calling:** does not work reliably

### nvidia/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **Strongest graded domains:** tool_use (87/100)
- **LocalScore / Hermes Score:** 92.0 / 69.3
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** 8
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 121s
- **Under load:** peak 96% GPU utilization, 61°C, 37W
- **Tool calling:** works

### nvidia/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 89.6 / 81.3
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 68 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Under load:** peak 96% GPU utilization, 64°C, 41W
- **Tool calling:** works

### unsloth/Qwen3.6-35B-A3B-NVFP4

- **Size / format:** 35B, NVFP4 (4-bit)
- **Official recommendation status:** Third-party/self-published NVFP4 quants of Qwen's own model — not on NVIDIA's short list of DGX Spark reference models, but a strong MoE agentic-coding model in its own right.
- **Best model for:** Best for a Hermes-style personal agent
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 88.2 / 84.3
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 64 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Under load:** peak 96% GPU utilization, 64°C, 49W
- **Tool calling:** works

### Qwen/Qwen4-35B-A3B

- **Size / format:** 35B, BF16 (full size)
- **Official recommendation status:** Qwen's newest MoE (released 2026-12-03): hybrid linear/sparse attention, n-gram embeddings and a built-in MTP draft head, with a native 1M-token window. vLLM publishes an official DGX Spark (GB10) recipe, written for the official FP8 checkpoint. Benchmarked here at full BF16 precision on request; BF16 only just fits in the Spark's 128GB, which limits context and concurrency (see the leaderboard caveat). Qwen/Qwen4-35B-A3B-FP8 is the build the recipe targets.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 82.5 / 39.4
- **Biggest document it handled:** 15K tokens
- **Best-case speed:** 138 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 2 concurrent sessions
- **Load time:** 132s
- **Under load:** peak 96% GPU utilization, 69°C, 68W
- **Tool calling:** works

### Qwen/Qwen4-35B-A3B

- **Size / format:** 35B, BF16 (full size)
- **Official recommendation status:** Qwen's newest MoE (released 2026-12-03): hybrid linear/sparse attention, n-gram embeddings and a built-in MTP draft head, with a native 1M-token window. vLLM publishes an official DGX Spark (GB10) recipe, written for the official FP8 checkpoint. Benchmarked here at full BF16 precision on request; BF16 only just fits in the Spark's 128GB, which limits context and concurrency (see the leaderboard caveat). Qwen/Qwen4-35B-A3B-FP8 is the build the recipe targets.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 77.0 / 77.0
- **Biggest document it handled:** 15K tokens
- **Best-case speed:** 36 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 16 concurrent sessions
- **Under load:** peak 96% GPU utilization, 69°C, 67W
- **Tool calling:** works

### nvidia/Gemma-4-31B-IT-NVFP4

- **Size / format:** 31B, NVFP4 (4-bit)
- **Official recommendation status:** Google's larger dense Gemma 4 — not MoE, so heavier per-token, but strong general quality.
- **Best model for:** Best at agentic/autonomous planning
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 69.1 / 80.6
- **Biggest document it handled:** 64K tokens
- **Best-case speed:** 7 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 256 concurrent sessions
- **Load time:** 735s
- **Under load:** peak 96% GPU utilization, 72°C, 76W
- **Tool calling:** works

### nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4

- **Size / format:** 30B, NVFP4 (4-bit)
- **Official recommendation status:** NVIDIA's own official small reference model for DGX Spark — the primary example in NVIDIA's own DGX Spark playbook.
- **Best model for:** Best at coding
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 80.7 / 46.5
- **Biggest document it handled:** 133K tokens
- **Best-case speed:** 87 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 2 concurrent sessions
- **Load time:** 231s
- **Under load:** peak 96% GPU utilization, 82°C, 83W
- **Tool calling:** does not work reliably

### RedHatAI/Muse-Glimmer-30B-NVFP4

- **Size / format:** 30B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Best model for:** Fastest (with real answers, not just fast garbage)
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 54.2 / 50.2
- **Biggest document it handled:** 120K tokens
- **Best-case speed:** 210 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 282s
- **Under load:** peak 96% GPU utilization, 77°C, 80W
- **Tool calling:** does not work reliably

### nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4

- **Size / format:** 30B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 77.1 / 37.2
- **Biggest document it handled:** 133K tokens
- **Best-case speed:** 85 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 201s
- **Under load:** peak 96% GPU utilization, 80°C, 90W
- **Tool calling:** does not work reliably

### nvidia/Qwen3.6-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** Same story as the 35B-A3B: a good dense agentic-coding model, not one of NVIDIA's official GB10 picks specifically, but published NVFP4 quants (including one under the nvidia/ org) run well here.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 76.8 / 37.0
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 10 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 2 concurrent sessions
- **Load time:** 131s
- **Under load:** peak 96% GPU utilization, 82°C, 89W
- **Tool calling:** works

### unsloth/Qwen3.8-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 78.1 / 62.9
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 10 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Load time:** 364s
- **Under load:** peak 96% GPU utilization, 81°C, 88W
- **Tool calling:** works

### unsloth/Qwen3.8-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** tool_use (100/100)
- **LocalScore / Hermes Score:** 70.4 / 51.4
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** 8
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 141s
- **Under load:** peak 96% GPU utilization, 70°C, 68W
- **Tool calling:** works

### unsloth/Qwen3.8-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** tool_use (73/100)
- **LocalScore / Hermes Score:** 58.1 / 67.8
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** 8
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 141s
- **Under load:** peak 96% GPU utilization, 65°C, 56W
- **Tool calling:** works

### nvidia/Qwen3.6-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** Same story as the 35B-A3B: a good dense agentic-coding model, not one of NVIDIA's official GB10 picks specifically, but published NVFP4 quants (including one under the nvidia/ org) run well here.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 66.9 / 82.1
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 12 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Under load:** peak 96% GPU utilization, 71°C, 69W
- **Tool calling:** works

### unsloth/Qwen3.8-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 68.7 / 79.8
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 11 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Under load:** peak 96% GPU utilization, 74°C, 69W
- **Tool calling:** works

### unsloth/Qwen3.8-27B-NVFP4

- **Size / format:** 27B, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** safety (100/100)
- **LocalScore / Hermes Score:** 72.2 / —
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** —
- **Tool calling:** not yet tested

### thinkingmachines/Inkling-2-Mini

- **Size / format:** 26B, NVFP4 + MXFP8 mixed (4/8-bit)
- **Official recommendation status:** Officially supported on a single DGX Spark — Thinking Machines' own model card lists 1x DGX Spark as target hardware, and the checkpoint ships natively in mixed NVFP4/MXFP8 (~20GB), so there is no separate Spark/CUDA build to look for. 26.4B total / 3.4B active looped MoE (middle 12 layers run three times, ~5.4B effective active). Served here with vLLM's own DGX Spark (GB10) recipe, which includes DSpark speculative decoding — the one vLLM row on the leaderboard that isn't plain autoregressive decoding.
- **Strongest graded domains:** instruction (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 85.5 / 49.3
- **Biggest document it handled:** 133K tokens
- **Best-case speed:** 27 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 366s
- **Under load:** peak 96% GPU utilization, 79°C, 75W
- **Tool calling:** works

### thinkingmachines/Inkling-2-Mini

- **Size / format:** 26B, NVFP4 + MXFP8 mixed (4/8-bit)
- **Official recommendation status:** Officially supported on a single DGX Spark — Thinking Machines' own model card lists 1x DGX Spark as target hardware, and the checkpoint ships natively in mixed NVFP4/MXFP8 (~20GB), so there is no separate Spark/CUDA build to look for. 26.4B total / 3.4B active looped MoE (middle 12 layers run three times, ~5.4B effective active). Served here with vLLM's own DGX Spark (GB10) recipe, which includes DSpark speculative decoding — the one vLLM row on the leaderboard that isn't plain autoregressive decoding.
- **Strongest graded domains:** robustness (100/100), structured (100/100), tool_use (100/100)
- **LocalScore / Hermes Score:** 84.6 / 48.5
- **Biggest document it handled:** 133K tokens
- **Best-case speed:** 32 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Under load:** peak 96% GPU utilization, 80°C, 78W
- **Tool calling:** works

### nvidia/Gemma-4-26B-A4B-NVFP4

- **Size / format:** 26B, NVFP4 (4-bit)
- **Official recommendation status:** Called out repeatedly as a popular community choice specifically for GB10 — a good efficiency/quality balance for a MoE model in this size class.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 79.9 / 79.0
- **Biggest document it handled:** 129K tokens
- **Best-case speed:** 30 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 256 concurrent sessions
- **Load time:** 292s
- **Under load:** peak 96% GPU utilization, 77°C, 73W
- **Tool calling:** works

### nvidia/Gemma-4-26B-A4B-NVFP4

- **Size / format:** 26B, NVFP4 (4-bit)
- **Official recommendation status:** Called out repeatedly as a popular community choice specifically for GB10 — a good efficiency/quality balance for a MoE model in this size class.
- **Strongest graded domains:** tool_use (73/100)
- **LocalScore / Hermes Score:** 73.9 / 70.1
- **Biggest document it handled:** —
- **Best-case speed:** not yet measured
- **Max concurrent requests tested:** 8
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 8 concurrent sessions
- **Load time:** 352s
- **Under load:** peak 96% GPU utilization, 62°C, 44W
- **Tool calling:** works

### google/gemma-4-12B-it

- **Size / format:** 12B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 69.8 / 79.0
- **Biggest document it handled:** 129K tokens
- **Best-case speed:** 8 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 256 concurrent sessions
- **Load time:** 292s
- **Under load:** peak 96% GPU utilization, 78°C, 87W
- **Tool calling:** works

### prism-ml/Ternary-Bonsai-2-9B-gguf

- **Size / format:** 9B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), robustness (100/100)
- **LocalScore / Hermes Score:** 84.5 / 60.2
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 39 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 16 concurrent sessions
- **Load time:** 5s
- **Under load:** peak 96% GPU utilization, 84°C, 93W
- **Tool calling:** works

### prism-ml/Ternary-Bonsai-2-9B-gguf

- **Size / format:** 9B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), structured (100/100)
- **LocalScore / Hermes Score:** 88.0 / 79.0
- **Biggest document it handled:** 124K tokens
- **Best-case speed:** 82 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 16 concurrent sessions
- **Under load:** peak 96% GPU utilization, 82°C, 92W
- **Tool calling:** works

### google/gemma-4-E4B-it

- **Size / format:** 4B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 71.1 / 54.3
- **Biggest document it handled:** 64K tokens
- **Best-case speed:** 19 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 251s
- **Under load:** peak 96% GPU utilization, 72°C, 74W
- **Tool calling:** works

### nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16

- **Size / format:** 4B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 71.1 / 55.3
- **Biggest document it handled:** 32K tokens
- **Best-case speed:** 19 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 181s
- **Under load:** peak 96% GPU utilization, 77°C, 91W
- **Tool calling:** works

### LiquidAI/LFM2.5-2.6B

- **Size / format:** 3B, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), safety (100/100)
- **LocalScore / Hermes Score:** 55.5 / 46.6
- **Biggest document it handled:** 66K tokens
- **Best-case speed:** 33 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 181s
- **Under load:** peak 96% GPU utilization, 79°C, 92W
- **Tool calling:** does not work reliably

### poolside/Laguna-S-2.1-NVFP4

- **Size / format:** unknown size, NVFP4 (4-bit)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** long_context (100/100), restraint (100/100), safety (100/100)
- **LocalScore / Hermes Score:** 63.0 / 50.5
- **Biggest document it handled:** 30K tokens
- **Best-case speed:** 17 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 4 concurrent sessions
- **Load time:** 925s
- **Under load:** peak 96% GPU utilization, 76°C, 78W
- **Tool calling:** does not work reliably

### RecursiveSI/flint

- **Size / format:** unknown size, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Best model for:** Most accurate (that isn't painfully slow)
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 84.5 / 64.7
- **Biggest document it handled:** 58K tokens
- **Best-case speed:** 23 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 16 concurrent sessions
- **Load time:** 592s
- **Under load:** peak 96% GPU utilization, 72°C, 66W
- **Tool calling:** works

### RecursiveSI/flint

- **Size / format:** unknown size, BF16 (full size)
- **Official recommendation status:** No specific official GB10 endorsement found for this exact repo — same architecture family as models that do get called out, but not confirmed itself.
- **Strongest graded domains:** instruction (100/100), long_context (100/100), restraint (100/100)
- **LocalScore / Hermes Score:** 84.1 / 62.4
- **Biggest document it handled:** 58K tokens
- **Best-case speed:** 25 tokens/sec
- **Max concurrent requests tested:** 32
- **Hermes-shaped traffic (tool chains, web search, long-context recall) tested up to:** 32 concurrent sessions
- **Under load:** peak 96% GPU utilization, 66°C, 37W
- **Tool calling:** works

## Coming soon — queued, not yet benchmarked

These are on the list for a future run but don't have real numbers yet — no scores are shown for these on purpose. This list updates itself as batches complete (filtered against what's actually been tested), not hand-maintained.

**Re-testing with the fixed pipeline** — The rest of the original 12-model batch, queued to re-run now that the max-num-seqs scaling, Gemma4 tool-calling, context-window detection, and speed-aware scoring fixes are in.

- `unsloth/Qwen3.6-27B-NVFP4`
- `unsloth/gemma-4-31B-it-NVFP4`
- `unsloth/gemma-4-26B-A4B-it-NVFP4`
- `Qwen/Qwen3.6-27B` (BF16)
- `Qwen/Qwen3.6-35B-A3B` (BF16)
- `google/gemma-4-31B-it` (BF16)
- `google/gemma-4-26B-A4B-it` (BF16)
- `deepreinforce-ai/Ornith-1.0-35B`

**Smallest meaningful** — Gemma 4's on-device tier (2026-04) — is there any real task this box can run near-instantly with tiny memory use?

- `google/gemma-4-E2B-it` (~2.3B effective, BF16)

**NVIDIA's other official DGX Spark models** — The rest of NVIDIA's own Nemotron 3 lineup (2026-03).

- `nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-NVFP4` (120B total/12B active MoE, NVFP4)
- `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` (same model, uncompressed)
- `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-FP8`

**Nemotron 3 Nano Omni** — Multimodal (video/audio/image/text) Mamba2-Transformer hybrid MoE, reasoning-tuned, 2026 — 3 precisions to compare.

- `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16`
- `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-FP8`
- `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-NVFP4`

**DiffusionGemma 26B-A4B-it** — Same Gemma 4 MoE backbone, but block-diffusion text generation instead of token-by-token autoregression — a genuinely different generation architecture, 2026.

- `google/diffusiongemma-26B-A4B-it` (BF16)
- `nvidia/diffusiongemma-26B-A4B-it-NVFP4` (NVFP4)

**Biggest that fits** — A community 25%-REAP-pruned NVFP4 quant of MiniMax M2.7 (2026-03), purpose-built and calibrated for a single GB10 box (98.9GB on disk) — the full un-pruned model needs 2x Spark.

- `saricles/MiniMax-M2.7-REAP-172B-A10B-NVFP4-GB10` (172B total/10B active MoE, NVFP4)

## Coming soon — new kinds of benchmarks, not just new models

Beyond just testing more models with the existing pipeline, these are new *kinds* of measurement planned for this project:

- **Fine-tuning benchmarks** — This box will also be used to benchmark fine-tuning workloads, not just inference: LoRA vs. full fine-tune training throughput, memory used during training at different model sizes/batch sizes, and how that trades off against the inference numbers already on this leaderboard. Not built yet — planned.
- **Context-handling / memory-management technique comparison** — The `speed` context probe reports the largest context a model handled, but not *how* different architectures manage that memory — KV-cache quantization, prefix-cache reuse across conversation turns, Mamba/hybrid-attention models that scale near-linearly with context vs. full-attention models that don't. Matters specifically for a multi-turn agentic harness like Hermes. Planned, not built yet.
- **Context × concurrency permutation testing** — Right now context size and concurrent-session capacity are measured separately (a single-stream context probe, and a fixed-small-context concurrency sweep). Testing the actual combination — e.g. how many concurrent 32K-context sessions this box sustains, not just how many concurrent short-prompt sessions — is on the list.

## NVIDIA's own official picks for DGX Spark / GB10

For context — NVIDIA's own shortlist, independent of what this project has gotten around to testing:

- **Nemotron 3 Nano (30B-A3B, NVFP4)** (`nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4`) — NVIDIA's primary reference model for DGX Spark — the official playbook's main example.
- **Nemotron 3 Super (120B-A12B, NVFP4)** (`nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-NVFP4`) — NVIDIA's flagship open agentic model, trained natively at NVFP4; the largest model that realistically fits a single 128GB GB10 box.

## Checked and skipped

Trending or requested models that turned out not to fit this hardware, or aren't loadable in vLLM (this project targets vLLM for now — SGLang support is future work, and GGUF-only releases are out of scope):

- **thinkingmachines/Inkling** (975B total / 41B active (MoE)) — Too large even at NVFP4 (~490GB of weights alone) — needs multiple nodes, not a single GB10 box.
- **prism-ml/Ternary-Bonsai** (1.58-bit ternary weights, 1.7B-27B) — Only published as GGUF/MLX — no vLLM-loadable format exists. The 2-9B size was benchmarked anyway through PrismML's llama.cpp fork (starred on the leaderboard); other sizes not run.
- **Mia-AiLab/Qwen3.8-27B-EXL3-3.5bpw** (27B dense, EXL3 3.5bpw (exllamav3 only)) — Not loadable in vLLM. Served fine via exllamav3 + tabbyAPI built for aarch64, but decoded at only ~16 tok/s, so a full thinking-on suite would have taken most of a day — dropped from the batch.
- **DeepSeek V4-Pro / V4-Flash (2026)** (1.6T / 284B total) — Smallest 2026 DeepSeek release is still 284B total — community recipes confirm this needs 2x DGX Spark nodes, not one.
- **MiniMax M2.7 (full, un-pruned)** (230B total / 10B active (MoE)) — ~130GB at NVFP4 — confirmed 2x-Spark-node deployments only; use the REAP-pruned single-node variant queued above instead.
- **GPT-OSS-20B / GPT-OSS-120B** (20B / 120B, MXFP4) — Requested, but released 2025-08-05 — dropped per this project's 2026-or-later rule for new candidates.
- **Phi-4-multimodal-instruct / Phi-4-reasoning-plus** (—) — Requested, but released 2025-02 / 2025-04-30 — dropped per this project's 2026-or-later rule for new candidates.

