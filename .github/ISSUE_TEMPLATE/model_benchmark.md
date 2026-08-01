---
name: Model Benchmark Submission
about: Submit benchmark results for a new model
title: "feat: add benchmark results for <model-name>"
labels: "benchmark submission"
assignees: ""
---

## Model Information

- **Model Name:** 
- **Model Size:** 
- **Quantization:** (e.g., NVFP4, AWQ, GGUF Q4_K_M)
- **Source:** (Hugging Face URL, Unsloth, etc.)
- **Serving Engine:** (vLLM, llama.cpp, SGLang)

## Benchmark Environment

- **DGX Spark Config:** (e.g., 128GB unified memory, single chip)
- **vLLM Version:** 
- **CUDA Version:** 

## Benchmark Summary

Paste the key results here or link to a gist:

### Eval Quality
```
Quality: X/100
Reliability: X/100
```

### Capacity (Max Concurrent Users)
```
orchestrator: X
coding_agent: X
chat_agent: X
```

### Speed
```
TTFT: X ms
Decode tok/s: X
```

### Hermes Score
```
Overall: X/100
```

## Additional Notes

[Any other relevant observations, issues encountered, etc.]
