# dgx_spark_benchy leaderboard

_generated from `results/spark_bench_plus.csv`, 24 labeled run(s)_

## No.1 picks

**🏆 No.1 overall quality:** nvidia/Qwen3.6-35B-A3B-NVFP4 (reasoning: OFF) — LocalScore 92.0/100
  - 87/100 quality across the 22-task graded eval
  - Strongest domain: tool use (87/100)
  - Handles 8 concurrent agent/coding/chat sessions
  - Tool-calling confirmed working

**🤖 No.1 for a personal-agent harness:** nvidia/Qwen3.6-27B-NVFP4 (reasoning: OFF) — Hermes Score 82.1/100
  - 64/100 on real agent tasks (tools, web search, memory)
  - Tested up to 32 concurrent Hermes-shaped agent sessions without breaking
  - Starts responding quickly (low TTFT)
  - ~27B parameters

**Which one should you use?** For the most broadly accurate model on general tasks (coding, instructions, safety, long documents), go with **nvidia/Qwen3.6-35B-A3B-NVFP4 (reasoning: OFF)**. For a personal-agent harness specifically — tool calls, memory across turns, serving many concurrent sessions — **nvidia/Qwen3.6-27B-NVFP4 (reasoning: OFF)** is the stronger pick; see the Hermes Benchmark section below for why.


## Best model for...

*Different from the composite scores above on purpose -- these pick a winner for one specific thing you might care about, straight from the same raw measurements, no single number trying to represent everything at once. A model can win here and rank modestly on LocalScore/Hermes Score, or vice versa -- that's the point.*

| best for... | winner | why | size |
|---|---|---|---:|
| **Fastest (with real answers, not just fast garbage)** | RedHatAI/Muse-Glimmer-30B-NVFP4 (210 tok/s) | Highest peak decode speed among models that still cleared a basic quality bar (Quality ≥ 50/100) -- the pick when speed is what you care about most, as long as it's not getting things wrong to get there. | 30B |
| **Most accurate (that isn't painfully slow)** | RecursiveSI/flint (reasoning: ON) (88/100 quality) | Highest Quality score among models still doing at least 20 tokens/sec -- the pick when correctness matters most and you just need it to not crawl. | — |
| **Best at coding** | nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 (reasoning: ON) (100% coding accuracy) | Highest code-generation accuracy (exec-verified against test cases), speed not considered at all -- the pick for a coding assistant specifically. | 30B |
| **Best at tool calling** | unsloth/Qwen3.6-35B-A3B-NVFP4 (reasoning: ON) (100/100 tool-use quality) | Highest tool-use accuracy from the graded eval suite -- the pick for anything agentic that lives or dies on correctly calling functions. | 35B |
| **Best for a Hermes-style personal agent** | nvidia/Qwen3.6-27B-NVFP4 (reasoning: OFF) (82/100 Hermes Score) | Highest Hermes Score -- see the dedicated section below for the full breakdown. | 27B |
| **Best at agentic/autonomous planning** | nvidia/Gemma-4-31B-IT-NVFP4 (55/100 planning quality) | Highest score on the eval suite's autonomous_planning domain -- not told the exact steps, just a goal and a toolbox; the pick for a harness that needs the model to figure out its own plan, not just follow one. | 31B |
| **Most concurrent agent sessions** | unsloth/Qwen3.6-35B-A3B-NVFP4 (reasoning: ON) (32 concurrent) | Highest orchestrator capacity ceiling -- the pick when you need to share one box across the most simultaneous tool-chain agent sessions, not just serve one well. | 35B |
| **Best for long documents** | unsloth/Qwen3.6-35B-A3B-NVFP4 (reasoning: ON) (100/100 recall) | Highest score on the eval suite's long_context (needle-in-haystack) domain -- the pick for summarizing or answering questions about long documents, not just short chats. | 35B |
| **Best for structured/JSON output** | unsloth/Qwen3.6-35B-A3B-NVFP4 (reasoning: ON) (100/100 structured quality) | Highest score on the eval suite's structured domain -- the pick for a harness that parses the model's output programmatically and can't tolerate malformed JSON. | 35B |

## Overall quality ranking

*General-purpose accuracy across 22 graded tasks (tool use, coding, safety, instruction-following, and more). `LocalScore` is one 0-100 number combining how often the model got the task right (Quality), how consistent it was across repeats (Reliability), how good its accuracy-per-token was (Efficiency), and how fast it started responding (Responsiveness). `avg tok/s` is a blended average across every decode-speed reading recorded for this model — short quick tasks and long-context runs together — so it can land well below a model's best-case number; that peak (fastest single run) is what the "Fastest" category in Best model for... and the "Decode peak" column further down use instead.*

| model | label | LocalScore | Quality | Reliability | Efficiency | Responsiveness | avg tok/s | last run |
|---|---|---:|---:|---:|---:|---:|---:|---|
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | 92.0 | 86.7 | 100.0 | 97.0 | 93.1 | 316.9 | 2026-08-14T18:49:09 |
| prism-ml/Ternary-Bonsai-2-9B-gguf* | prism-ml-ternary-bonsai-2-9b-gguf-nothink | 88.0 | 78.3 | 95.0 | 100.0 | 92.7 | 68.1 | 2026-10-24T18:13:32 |
| thinkingmachines/Inkling-2-Mini* | thinkingmachines-inkling-2-mini | 85.5 | 88.0 | 95.2 | 100.0 | 58.2 | 276.2 | 2026-11-28T12:51:30 |
| thinkingmachines/Inkling-2-Mini* | thinkingmachines-inkling-2-mini-nothink | 84.6 | 83.6 | 90.0 | 100.0 | 67.6 | 166.9 | 2026-11-28T13:15:27 |
| prism-ml/Ternary-Bonsai-2-9B-gguf* | prism-ml-ternary-bonsai-2-9b-gguf | 84.5 | 83.6 | 99.7 | 100.0 | 59.5 | 674.0 | 2026-10-24T18:02:17 |
| RecursiveSI/flint* | recursivesi-flint | 84.5 | 88.2 | 96.9 | 100.0 | 51.4 | 173.3 | 2026-10-24T23:42:42 |
| RecursiveSI/flint* | recursivesi-flint-nothink | 84.1 | 86.1 | 94.6 | 100.0 | 55.5 | 148.4 | 2026-10-25T01:18:18 |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 83.7 | 87.1 | 97.9 | 100.0 | 48.9 | 747.4 | 2026-08-15T23:24:25 |
| Qwen/Qwen4-35B-A3B* | qwen-qwen4-35b-a3b | 82.5 | 82.6 | 90.3 | 100.0 | 59.1 | 116.8 | 2026-12-04T17:50:57 |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 80.7 | 63.6 | 99.7 | 100.0 | 85.6 | 62.0 | 2026-08-16T14:56:00 |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 79.9 | 87.0 | 100.0 | 39.6 | 88.9 | 31.7 | 2026-08-14T22:30:40 |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 78.1 | 81.9 | 99.6 | 100.0 | 31.8 | 79.1 | 2026-08-16T04:20:10 |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 77.1 | 63.4 | 99.7 | 100.0 | 67.9 | 190.1 | 2026-08-16T14:20:13 |
| Qwen/Qwen4-35B-A3B* | qwen-qwen4-35b-a3b-nothink | 77.0 | 82.5 | 98.4 | 44.7 | 80.7 | 32.3 | 2026-12-04T18:11:22 |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 76.8 | 87.7 | 97.0 | 100.0 | 14.0 | 528.4 | 2026-08-15T16:32:12 |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 71.1 | 77.5 | 100.0 | 24.8 | 81.6 | 19.9 | 2026-08-14T21:27:31 |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | 71.1 | 78.8 | 98.6 | 25.3 | 78.8 | 21.7 | 2026-10-24T21:26:28 |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 69.8 | 86.7 | 99.8 | 11.3 | 67.5 | 8.0 | 2026-08-14T20:57:24 |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 69.1 | 86.7 | 99.8 | 10.2 | 65.1 | 7.9 | 2026-08-15T00:00:04 |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | 68.7 | 87.7 | 99.6 | 14.5 | 56.9 | 13.9 | 2026-08-16T05:35:38 |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | 66.9 | 78.7 | 97.3 | 15.9 | 68.3 | 21.7 | 2026-08-15T17:19:15 |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 63.0 | 57.9 | 96.8 | 21.3 | 90.9 | 11.6 | 2026-08-15T20:36:33 |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 55.5 | 42.9 | 98.5 | 42.1 | 64.8 | 22.8 | 2026-08-14T22:05:25 |
| RedHatAI/Muse-Glimmer-30B-NVFP4* | muse-glimmer-30b-nvfp4 | 54.2 | 63.9 | 100.0 | 15.3 | 37.2 | 22.2 | 2026-08-16T13:55:37 |

\* Not served through the standard vLLM recipe every other entry uses, because no vLLM-loadable build of this exact checkpoint exists -- so its numbers come from a different inference engine (llama.cpp, PrismML fork -- required for its PQ2_0 ternary GGUF type) and are not strictly apples-to-apples with the vLLM rows (different kernels, batching and scheduling, and no vLLM tool-call parser; the eval/capacity/hermes/speed/checks suite and its settings are otherwise identical). Exact command in the Detailed leaderboard and METHODOLOGY.md.
\* Served on the standard vLLM engine but with vLLM's own DGX Spark recipe for this model, which -- unlike every other vLLM row -- turns on speculative decoding (DSpark, a draft head shipped inside the official checkpoint), so its decode speed is not plain autoregressive like the rest. Its -nothink row uses reasoning_effort="none" (the model's own minimum; per its model card this lowers but does not fully disable reasoning). Its low agent (orchestrator/Hermes) scores are mostly real behaviour under single-turn grading: it calls one tool and waits for the result, or asks for a missing date, rather than chaining every call in one reply. See METHODOLOGY.md.
\* Not served through the standard vLLM recipe every other entry uses, because no vLLM-loadable build of this exact checkpoint exists -- so its numbers come from a different inference engine (SGLang, the only engine Flint supports) and are not strictly apples-to-apples with the vLLM rows (different kernels, batching and scheduling, and no vLLM tool-call parser; the eval/capacity/hermes/speed/checks suite and its settings are otherwise identical). Exact command in the Detailed leaderboard and METHODOLOGY.md.
\* Full-precision BF16 checkpoint, served on vLLM's own Qwen4 image with the model's DGX Spark recipe, which -- like Inkling -- turns on speculative decoding (MTP, a draft head inside the official checkpoint), so decode speed is not plain autoregressive. BF16 only just fits: its 106GiB of weights (incl. a 38GiB n-gram table kept in GPU memory) leave ~46K tokens of KV cache, so it was served at a 32K context (not 262K) with a smaller 4096-token prefill chunk, which caps the long-context sweep at 16K and limits how many long conversations fit at once. The official FP8/NVFP4 builds would not have these limits. See METHODOLOGY.md.
\* No vLLM-compatible tool-call/reasoning parser exists for this model's custom "Onyx ATEM" chat template -- confirmed 2026-08-16, no matching vLLM plugin available. A harness-side workaround (spark_bench_plus.py's chat_stream) strips its raw reasoning text before grading, which should help plain-text domains, but its tool calls are also raw text that never reaches vLLM's tool_calls field, so tool-use-dependent numbers specifically may still understate this model's real capability. See METHODOLOGY.md.

## How many people can use it at once

*The peak number of simultaneous requests of that traffic type this box was actually tested against — `orchestrator` is multi-step tool-chain traffic (the shape an autonomous agent sends), `coding_agent` is code-generation requests, `chat_agent` is casual back-and-forth conversation. All three are swept over the same concurrency levels (1, 2, 4, 8, 16, 32), so the numbers are directly comparable to each other.*

| model | label | tool-chain agents | coding agents | chat sessions | tool-calling works? |
|---|---|---:|---:|---:|:---:|
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 32 | 32 | 32 | ✅ |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 32 | 2 | 32 | ✅ |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 32 | 32 | 32 | ✅ |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 32 | 32 | 2 | ✅ |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | 32 | 32 | 16 | ✅ |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | 32 | 32 | 32 | ✅ |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | 32 | 32 | 32 | ✅ |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | 32 | 32 | 32 | ✅ |
| RecursiveSI/flint | recursivesi-flint | 32 | 32 | 32 | ✅ |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | 32 | 32 | 2 | ✅ |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | 32 | 32 | 32 | ✅ |
| Qwen/Qwen4-35B-A3B | qwen-qwen4-35b-a3b | 32 | 32 | 32 | ✅ |
| Qwen/Qwen4-35B-A3B | qwen-qwen4-35b-a3b-nothink | 32 | 32 | 32 | ✅ |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 16 | 32 | 32 | ✅ |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 16 | 32 | 32 | ✅ |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 16 | 32 | 32 | ✅ |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | 16 | 32 | 32 | ✅ |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | 8 | 8 | — | ✅ |
| RecursiveSI/flint | recursivesi-flint-nothink | 2 | 32 | 32 | ✅ |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 1 | 32 | 16 | ❌ |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 1 | 32 | 16 | ❌ |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 1 | 32 | 16 | ❌ |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | 1 | 32 | 16 | ❌ |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 1 | 32 | 16 | ❌ |

## Hermes Benchmark — best model for a personal-agent harness

*One 0-100 number for "how good would this model be behind a Hermes-style personal agent": 50% how well it actually completes real agent tasks (tool use, web search, remembering things across a conversation), 30% how many concurrent sessions it handles without breaking, 20% how quickly it starts responding. `Quality` here is a *different* 7-task set from the Overall table's 22-task `Quality` above, and `Responsiveness` here is baseline time-to-first-token only (not the Overall table's total-reply-time version) — see the glossary on the HTML leaderboard for the full breakdown.*

| model | label | Hermes Score | Quality | Capacity | Responsiveness | approx size |
|---|---|---:|---:|---:|---:|---:|
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | 82.1 | 64.1 | 100.0 | 100.0 | 27B |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 80.6 | 61.1 | 100.0 | 100.0 | 31B |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | 79.8 | 59.6 | 100.0 | 100.0 | 27B |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 79.0 | 58.1 | 100.0 | 100.0 | 26B |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 79.0 | 58.1 | 100.0 | 100.0 | 12B |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | 79.0 | 58.1 | 100.0 | 100.0 | 9B |
| Qwen/Qwen4-35B-A3B | qwen-qwen4-35b-a3b-nothink | 77.0 | 54.0 | 100.0 | 100.0 | 35B |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4-boosted-nothink | 69.3 | 68.7 | 50.0 | 100.0 | 35B |
| RecursiveSI/flint | recursivesi-flint | 64.7 | 65.7 | 100.0 | 9.2 | — |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 62.9 | 59.1 | 100.0 | 16.7 | 27B |
| RecursiveSI/flint | recursivesi-flint-nothink | 62.4 | 61.1 | 100.0 | 9.4 | — |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | 60.2 | 53.5 | 100.0 | 17.1 | 9B |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | 55.3 | 55.6 | 25.0 | 100.0 | 4B |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 54.3 | 53.5 | 25.0 | 100.0 | 4B |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 50.5 | 46.1 | 25.0 | 100.0 | — |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | 50.2 | 45.5 | 25.0 | 100.0 | 30B |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | 49.3 | 58.1 | 50.0 | 26.0 | 26B |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 49.1 | 58.1 | 50.0 | 25.5 | 35B |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | 48.5 | 52.0 | 50.0 | 37.3 | 26B |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 46.6 | 38.2 | 25.0 | 100.0 | 3B |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 46.5 | 45.5 | 12.5 | 100.0 | 30B |
| Qwen/Qwen4-35B-A3B | qwen-qwen4-35b-a3b | 39.4 | 51.5 | 12.5 | 49.5 | 35B |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 37.2 | 45.5 | 25.0 | 35.0 | 30B |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 37.0 | 64.1 | 12.5 | 5.8 | 27B |

**Smallest model that's actually good enough (70+/100):** prism-ml/Ternary-Bonsai-2-9B-gguf (reasoning: OFF) (~9B, score 79.0) — the one to reach for if you're tight on memory.  
**Largest model tested:** Qwen/Qwen4-35B-A3B (reasoning: OFF) (~35B, score 77.0) — the highest-quality option this box can run.


## Context scaling — does speed hold up as documents get longer?

*Same-model decode speed at its smallest vs. largest tested context, both from the same `speed` sweep run (not mixed across old and new runs). `Stability` is `100 × (tok/s at largest context) / (tok/s at smallest context)` — 100% means no slowdown at all as the prompt grows; a low number means the model falls off hard on long documents even though it might look fine on a short prompt. `Peak (any context)` is the single fastest decode_tps ever recorded for this model at any context size, with no quality filter — the honest answer to "how fast can this thing go, period." `reasoning?` is derived from whether any measured reasoning time was ever recorded for this label (checks/eval/hermes commands), not a name guess.*

| model | label | reasoning? | @ smallest ctx | @ largest ctx | stability | peak (any context) |
|---|---|:---:|---:|---:|---:|---:|
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | no | 12 tok/s @3K tokens | 12 tok/s @60K tokens | 96% | 210 tok/s |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | no | 17 tok/s @3K tokens | 16 tok/s @15K tokens | 96% | 17 tok/s |
| Qwen/Qwen4-35B-A3B | qwen-qwen4-35b-a3b-nothink | no | 36 tok/s @3K tokens | 34 tok/s @15K tokens | 93% | 36 tok/s |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | nvidia-nvidia-nemotron-35-bolt-e4b-bf16 | no | 19 tok/s @4K tokens | 17 tok/s @32K tokens | 92% | 19 tok/s |
| google/gemma-4-12B-it | google-gemma-4-12b-it | no | 7 tok/s @4K tokens | 7 tok/s @129K tokens | 91% | 8 tok/s |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | no | 7 tok/s @4K tokens | 6 tok/s @64K tokens | 91% | 7 tok/s |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 🧠 yes | 78 tok/s @4K tokens | 70 tok/s @133K tokens | 90% | 87 tok/s |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | no | 33 tok/s @4K tokens | 29 tok/s @66K tokens | 87% | 33 tok/s |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | no | 19 tok/s @4K tokens | 16 tok/s @64K tokens | 86% | 19 tok/s |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | no | 29 tok/s @4K tokens | 25 tok/s @129K tokens | 84% | 30 tok/s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4-nothink | 🧠 yes | 11 tok/s @3K tokens | 9 tok/s @124K tokens | 81% | 11 tok/s |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4-nothink | 🧠 yes | 12 tok/s @3K tokens | 9 tok/s @124K tokens | 80% | 12 tok/s |
| RecursiveSI/flint | recursivesi-flint-nothink | 🧠 yes | 25 tok/s @3K tokens | 20 tok/s @58K tokens | 79% | 25 tok/s |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf-nothink | no | 82 tok/s @3K tokens | 33 tok/s @124K tokens | 41% | 82 tok/s |
| RecursiveSI/flint | recursivesi-flint | 🧠 yes | 23 tok/s @3K tokens | 8 tok/s @58K tokens | 33% | 23 tok/s |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 🧠 yes | 10 tok/s @3K tokens | 2 tok/s @124K tokens | 22% | 10 tok/s |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 🧠 yes | 10 tok/s @3K tokens | 2 tok/s @124K tokens | 20% | 10 tok/s |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 🧠 yes | 64 tok/s @4K tokens | 12 tok/s @133K tokens | 19% | 85 tok/s |
| prism-ml/Ternary-Bonsai-2-9B-gguf | prism-ml-ternary-bonsai-2-9b-gguf | 🧠 yes | 39 tok/s @3K tokens | 6 tok/s @124K tokens | 16% | 39 tok/s |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini | 🧠 yes | 27 tok/s @4K tokens | 4 tok/s @133K tokens | 14% | 27 tok/s |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 🧠 yes | 58 tok/s @3K tokens | 8 tok/s @124K tokens | 13% | 58 tok/s |
| thinkingmachines/Inkling-2-Mini | thinkingmachines-inkling-2-mini-nothink | 🧠 yes | 32 tok/s @4K tokens | 4 tok/s @133K tokens | 13% | 32 tok/s |

**Reasoning models average stability: 40%** (n=12) vs. **non-reasoning models: 86%** (n=10) — reasoning models degrade more at long context on this box.

**Most stable at long context:** RedHatAI/Muse-Glimmer-30B-NVFP4 (muse-glimmer-30b-nvfp4) (96% stability) — the pick for a harness that regularly hands over long documents, not just short prompts.  
**Fastest single-context peak (no quality filter):** RedHatAI/Muse-Glimmer-30B-NVFP4 (muse-glimmer-30b-nvfp4) (210 tok/s) — the raw ceiling, irrespective of whether the answer was actually any good.

