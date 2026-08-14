# dgx_spark_benchy leaderboard

_generated from `results/spark_bench_plus.csv`, 13 labeled run(s)_

## No.1 picks

**🏆 No.1 overall quality:** nvidia/Gemma-4-26B-A4B-NVFP4 — LocalScore 71.8/100
  - 70/100 quality across the 22-task graded eval
  - Strongest domain: instruction (100/100)
  - 30 tok/s peak decode speed
  - Handles 32 concurrent agent/coding/chat sessions

**🤖 No.1 for a personal-agent harness:** nvidia/Gemma-4-26B-A4B-NVFP4 — Hermes Score 85.1/100
  - 70/100 on real agent tasks (tools, web search, memory)
  - Tested up to 256 concurrent Hermes-shaped agent sessions without breaking
  - Starts responding quickly (low TTFT)
  - ~26B parameters

**nvidia/Gemma-4-26B-A4B-NVFP4** leads both benchmarks outright right now — the standout pick on this box whether you care about general-purpose accuracy or agent-harness fitness.


## Best model for...

*Different from the composite scores above on purpose -- these pick a winner for one specific thing you might care about, straight from the same raw measurements, no single number trying to represent everything at once. A model can win here and rank modestly on LocalScore/Hermes Score, or vice versa -- that's the point.*

| best for... | winner | why | size |
|---|---|---|---:|
| **Fastest (with real answers, not just fast garbage)** | RedHatAI/Muse-Glimmer-30B-NVFP4 (210 tok/s) | Highest peak decode speed among models that still cleared a basic quality bar (Quality ≥ 50/100) -- the pick when speed is what you care about most, as long as it's not getting things wrong to get there. | 30B |
| **Most accurate (that isn't painfully slow)** | nvidia/Gemma-4-26B-A4B-NVFP4 (70/100 quality) | Highest Quality score among models still doing at least 20 tokens/sec -- the pick when correctness matters most and you just need it to not crawl. | 26B |
| **Best at coding** | nvidia/Qwen3.6-35B-A3B-NVFP4 (100% coding accuracy) | Highest code-generation accuracy (exec-verified against test cases), speed not considered at all -- the pick for a coding assistant specifically. | 35B |
| **Best at tool calling** | unsloth/Qwen3.8-27B-NVFP4 (100/100 tool-use quality) | Highest tool-use accuracy from the graded eval suite -- the pick for anything agentic that lives or dies on correctly calling functions. | 27B |
| **Best for a Hermes-style personal agent** | nvidia/Gemma-4-26B-A4B-NVFP4 (85/100 Hermes Score) | Highest Hermes Score -- see the dedicated section below for the full breakdown. | 26B |
| **Best at agentic/autonomous planning** | nvidia/Gemma-4-31B-IT-NVFP4 (55/100 planning quality) | Highest score on the eval suite's autonomous_planning domain -- not told the exact steps, just a goal and a toolbox; the pick for a harness that needs the model to figure out its own plan, not just follow one. | 31B |
| **Most concurrent agent sessions** | nvidia/Qwen3.6-35B-A3B-NVFP4 (32 concurrent) | Highest orchestrator capacity ceiling -- the pick when you need to share one box across the most simultaneous tool-chain agent sessions, not just serve one well. | 35B |
| **Best for long documents** | nvidia/Qwen3.6-35B-A3B-NVFP4 (100/100 recall) | Highest score on the eval suite's long_context (needle-in-haystack) domain -- the pick for summarizing or answering questions about long documents, not just short chats. | 35B |
| **Best for structured/JSON output** | nvidia/Gemma-4-31B-IT-NVFP4 (100/100 structured quality) | Highest score on the eval suite's structured domain -- the pick for a harness that parses the model's output programmatically and can't tolerate malformed JSON. | 31B |

## Overall quality ranking

*General-purpose accuracy across 22 graded tasks (tool use, coding, safety, instruction-following, and more). `LocalScore` is one 0-100 number combining how often the model got the task right (Quality), how consistent it was across repeats (Reliability), how good its accuracy-per-token was (Efficiency), and how fast it started responding (Responsiveness). `avg tok/s` is a blended average across every decode-speed reading recorded for this model — short quick tasks and long-context runs together — so it can land well below a model's best-case number; that peak (fastest single run) is what the "Fastest" category in Best model for... and the "Decode peak" column further down use instead.*

| model | label | LocalScore | Quality | Reliability | Efficiency | Responsiveness | avg tok/s | last run |
|---|---|---:|---:|---:|---:|---:|---:|---|
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 71.8 | 69.5 | 100.0 | 39.8 | 87.6 | 31.9 | 2026-08-07T06:43:16 |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 69.7 | 53.1 | 89.6 | 100.0 | 61.6 | 253.9 | 2026-08-13T14:23:13 |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 63.6 | 38.2 | 90.8 | 76.1 | 87.9 | 51.5 | 2026-08-07T03:26:22 |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | 62.7 | 51.5 | 87.1 | 100.0 | 32.2 | 158.8 | 2026-08-07T03:16:47 |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | 62.6 | 64.6 | 90.1 | 100.0 | 0.0 | 123.0 | 2026-08-13T14:11:29 |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 62.4 | 60.0 | 100.0 | 24.7 | 77.5 | 20.0 | 2026-08-07T07:42:54 |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 61.6 | 65.2 | 98.9 | 87.4 | 0.0 | 29.0 | 2026-08-14T16:45:30 |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 60.9 | 53.3 | 96.5 | 21.8 | 90.3 | 14.0 | 2026-08-07T07:26:02 |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 59.5 | 73.8 | 99.8 | 10.2 | 46.7 | 7.6 | 2026-08-07T06:29:24 |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 59.1 | 47.8 | 83.3 | 100.0 | 25.3 | 234.1 | 2026-08-07T03:50:19 |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 58.7 | 69.2 | 99.8 | 11.2 | 51.5 | 6.0 | 2026-08-07T08:16:39 |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 53.6 | 49.9 | 90.8 | 87.6 | 0.0 | 67.9 | 2026-08-07T05:47:21 |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 44.4 | 32.7 | 95.7 | 42.0 | 34.7 | 27.4 | 2026-08-07T08:30:03 |

## How many people can use it at once

*The peak number of simultaneous requests of that traffic type this box was actually tested against — `orchestrator` is multi-step tool-chain traffic (the shape an autonomous agent sends), `coding_agent` is code-generation requests, `chat_agent` is casual back-and-forth conversation. All three are swept over the same concurrency levels (1, 2, 4, 8, 16, 32), so the numbers are directly comparable to each other.*

| model | label | tool-chain agents | coding agents | chat sessions | tool-calling works? |
|---|---|---:|---:|---:|:---:|
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | 32 | 2 | 32 | ✅ |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 32 | 2 | 32 | ✅ |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 32 | 32 | 32 | ✅ |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 32 | 32 | 32 | ✅ |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 32 | 32 | 32 | ✅ |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | 32 | 32 | 32 | ✅ |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 32 | 32 | 32 | ✅ |
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 16 | 32 | 32 | ✅ |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 16 | 32 | 32 | ✅ |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 16 | 32 | 32 | ✅ |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 1 | 4 | 32 | ❌ |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 1 | 2 | 16 | ❌ |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 1 | 32 | 16 | ❌ |

## Hermes Benchmark — best model for a personal-agent harness

*One 0-100 number for "how good would this model be behind a Hermes-style personal agent": 50% how well it actually completes real agent tasks (tool use, web search, remembering things across a conversation), 30% how many concurrent sessions it handles without breaking, 20% how quickly it starts responding. `Quality` here is a *different* 7-task set from the Overall table's 22-task `Quality` above, and `Responsiveness` here is baseline time-to-first-token only (not the Overall table's total-reply-time version) — see the glossary on the HTML leaderboard for the full breakdown.*

| model | label | Hermes Score | Quality | Capacity | Responsiveness | approx size |
|---|---|---:|---:|---:|---:|---:|
| nvidia/Gemma-4-26B-A4B-NVFP4 | nvidia-gemma-4-26b-a4b-nvfp4 | 85.1 | 70.2 | 100.0 | 100.0 | 26B |
| google/gemma-4-12B-it | google-gemma-4-12b-it | 83.6 | 67.2 | 100.0 | 100.0 | 12B |
| nvidia/Gemma-4-31B-IT-NVFP4 | nvidia-gemma-4-31b-it-nvfp4 | 82.1 | 64.1 | 100.0 | 100.0 | 31B |
| google/gemma-4-E4B-it | google-gemma-4-e4b-it | 73.0 | 46.0 | 100.0 | 100.0 | 4B |
| nvidia/Qwen3.6-35B-A3B-NVFP4 | nvidia-qwen36-35b-a3b-nvfp4 | 67.9 | 64.6 | 100.0 | 27.8 | 35B |
| unsloth/Qwen3.6-35B-A3B-NVFP4 | unsloth-qwen36-35b-a3b-nvfp4 | 67.8 | 64.6 | 100.0 | 27.2 | 35B |
| nvidia/Qwen3.6-27B-NVFP4 | nvidia-qwen36-27b-nvfp4 | 67.0 | 71.7 | 100.0 | 5.8 | 27B |
| unsloth/Qwen3.8-27B-NVFP4 | unsloth-qwen38-27b-nvfp4 | 66.6 | 64.1 | 100.0 | 22.6 | 27B |
| nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 | nemotron-3.5-lightning-30b-a3b-nvfp4 | 58.4 | 42.9 | 100.0 | 34.6 | 30B |
| RedHatAI/Muse-Glimmer-30B-NVFP4 | muse-glimmer-30b-nvfp4 | 56.7 | 49.0 | 100.0 | 11.1 | 30B |
| LiquidAI/LFM2.5-2.6B | liquidai-lfm25-26b | 44.8 | 34.5 | 25.0 | 100.0 | 3B |
| poolside/Laguna-S-2.1-NVFP4 | poolside-laguna-s-21-nvfp4 | 44.5 | 33.9 | 25.0 | 100.0 | — |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4 | nvidia-nvidia-nemotron-3-nano-30b-a3b-nvfp4 | 44.1 | 40.6 | 12.5 | 100.0 | 30B |

**Smallest model that's actually good enough (70+/100):** google/gemma-4-E4B-it (~4B, score 73.0) — the one to reach for if you're tight on memory.  
**Largest model tested:** nvidia/Gemma-4-31B-IT-NVFP4 (~31B, score 82.1) — the highest-quality option this box can run.

