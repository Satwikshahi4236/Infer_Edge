# Ollama Benchmark System — Quick Reference

## What This System Does

A **production-ready benchmarking framework** for evaluating small language models (3B-7B) running locally via Ollama. Measures inference performance, enforces structured JSON output, and enables comparative analysis across models.

## Key Features at a Glance

| Feature | Benefit |
|---------|---------|
| **Deterministic JSON Output** | Schema validation + Pydantic ensures valid, structured results |
| **Intelligent Retry Logic** | Exponential backoff, custom fallbacks, adaptive strategies |
| **Comprehensive Metrics** | Tokens/sec, TTFT, latency, memory, GPU utilization |
| **Temperature Analysis** | Compare deterministic (0.0) vs stochastic (0.7) inference |
| **Experiment Reproducibility** | Seed control, metadata tracking, version history |
| **Multi-Model Comparison** | Easy A/B testing across Llama, Phi, Mistral |
| **Hierarchical Logging** | JSON + CSV outputs, HTML reports, structured metadata |

## System Architecture in 30 Seconds

```
User Input (Prompts)
        ↓
    Models (Ollama)
        ↓
  Inference Executor (with timing)
        ↓
  Output Validation (JSON Schema + Pydantic)
        ↓
   Metrics Collection (throughput, memory, latency)
        ↓
  Experiment Logger (JSON/CSV/HTML)
        ↓
 Results (data/outputs/TIMESTAMP/)
```

## Folder Structure

```
src/
├── config.py              # Configuration management
├── models/                # Ollama API wrapper
├── schemas/               # Pydantic output validation
├── inference/             # Retry logic & execution
├── benchmarking/          # Metrics collection
├── experiments/           # Benchmark orchestration
├── logging_/              # Result logging
└── utils/                 # Helpers

config/
└── default.yaml          # Default settings

tests/
└── [unit & integration tests]

docker/
├── Dockerfile            # Containerization
└── docker-compose.yml    # Full stack setup
```

## Quick Start Commands

```bash
# 1. Setup (one-time)
git clone <repo> && cd ollama-benchmark
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
ollama serve &              # Background
ollama pull llama3.2:3b phi:mini mistral:7b

# 2. Run benchmark
python -m src.experiments.benchmark_suite

# 3. View results
ls -la data/outputs/*/summary_report.html
open data/outputs/*/summary_report.html  # macOS
xdg-open data/outputs/*/summary_report.html  # Linux
```

## Core Classes & APIs

### Model Management
```python
from src.models.ollama_client import ModelManager
from src.config import ModelConfig

model = ModelManager(ModelConfig(name='mistral:7b'))
result = model.generate(prompt="...", temperature=0.0)
print(f"{result.tokens_per_sec:.2f} tok/s")
```

### Schema Validation
```python
from src.schemas.output_schemas import OutputValidator

is_valid, parsed, error = OutputValidator.validate(
    'classification', 
    {'category': 'positive', 'confidence': 0.95}
)
```

### Metrics Collection
```python
from src.benchmarking.metrics import MetricsCollector

collector = MetricsCollector()
agg = collector.aggregate('mistral:7b', 'classification', 0.0)
print(f"Mean: {agg.mean_tokens_per_sec:.2f} ± {agg.std_tokens_per_sec:.2f}")
```

### Experiment Execution
```python
from src.experiments.benchmark_suite import run_full_benchmark

suite = run_full_benchmark(
    models=['llama3.2:3b', 'mistral:7b'],
    tasks=['classification', 'summarization'],
    num_runs=5,
    temperatures=[0.0, 0.7]
)
```

## Configuration Guide

Edit `config/default.yaml`:

```yaml
models:
  mistral:7b:
    context_window: 32768      # Prompt context size
    max_tokens: 4096           # Max output tokens
    gpu_layers: null           # null = auto-detect
    memory_estimate_gb: 14.0   # For planning

benchmarking:
  measurement_runs: 5          # Runs per config
  temperatures: [0.0, 0.7]     # Compare determinism
  timeout_sec: 300             # Inference timeout
```

## Output Interpretation

### Metrics CSV Columns

| Column | Meaning |
|--------|---------|
| `tokens_per_sec` | Throughput (higher = faster) |
| `total_latency_sec` | End-to-end inference time |
| `time_to_first_token_sec` | Delay until first token |
| `peak_memory_mb` | Maximum RAM during run |
| `output_valid` | Schema validation passed |
| `retry_count` | Retries needed to succeed |

### Comparison Example

```python
# After running benchmark
suite = BenchmarkSuite()
summary = suite.get_summary_stats()

print("Model Rankings by Throughput:")
for model, stats in sorted(
    summary['models'].items(),
    key=lambda x: x[1]['mean_tokens_per_sec'],
    reverse=True
):
    print(f"  {model}: {stats['mean_tokens_per_sec']:.1f} tok/s")
```

## Temperature Experiments Explained

| Aspect | Temp 0.0 (Deterministic) | Temp 0.7 (Stochastic) |
|--------|--------------------------|----------------------|
| **Output** | Same every time | Different each run |
| **Speed** | Slightly faster | Slightly slower |
| **Use Case** | Classification, reasoning | Creative writing, brainstorming |
| **Variance** | ~0% | High entropy |

**Key Insight**: Compare both temperatures to understand model behavior range. Deterministic outputs are better for validation and benchmarking.

## Performance Tips

1. **Fastest**: Llama 3.2 3B at temperature 0.0 with batch size 1
2. **Most Accurate**: Mistral 7B (at cost of speed)
3. **Best Balance**: Phi-mini (2.7B, good speed/quality)
4. **Memory-Efficient**: Llama 3.2 3B (~6GB) vs Mistral (~14GB)

## Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| "Connection refused" | `ollama serve` not running |
| Slow inference | Check GPU with `nvidia-smi` |
| Memory errors | Reduce `context_window` in config |
| Validation fails | Check JSON schema in `schemas/output_schemas.py` |
| Models not found | Run `ollama pull llama3.2:3b` etc. |

## Docker Quick Start

```bash
docker-compose -f docker/docker-compose.yml up
# Results appear in data/outputs/ on host
```

## Extending the System

### Add New Task Type
1. Create Pydantic schema in `schemas/output_schemas.py`
2. Add to `OutputValidator.SCHEMA_MAP`
3. Create prompt template in `experiments/benchmark_suite.py`
4. Run benchmark with new task name

### Add Custom Metrics
1. Extend `InferenceMetrics` dataclass
2. Calculate in `create_inference_metrics()`
3. Serialize in `ExperimentLogger.to_csv()`

### Add New Model
```yaml
# config/default.yaml
models:
  llama:13b:
    endpoint: http://localhost:11434
    context_window: 8192
    max_tokens: 2048
    memory_estimate_gb: 20.0
```

## Results Location

After running, find results here:

```
data/outputs/20240315_144532/
├── metadata.json                  # Experiment config
├── summary_report.html            # Open in browser
├── mistral:7b_metrics.csv         # Raw metrics
└── aggregated/                    # Aggregated results
    └── mistral:7b_classification_temp0.0.json
```

## Metrics Export Formats

| Format | Best For | Location |
|--------|----------|----------|
| **JSON** | Machine parsing | `*/metrics/` |
| **CSV** | Spreadsheet analysis | `*_metrics.csv` |
| **HTML** | Visualization | `summary_report.html` |
| **YAML** | Configuration | `config/*.yaml` |

## Monitoring During Run

```bash
# Terminal 1: Watch Ollama
tail -f data/outputs/*/experiment.log

# Terminal 2: Monitor system
# macOS
watch -n 1 "ps aux | grep ollama | grep -v grep"

# Linux
watch -n 1 "nvidia-smi"  # For GPU
```

## Key Decisions

**Why Pydantic?**
- Automatic validation
- Clear error messages
- JSON schema generation
- Type-safe Python

**Why Ollama?**
- Easy local deployment
- No GPU required (but supported)
- Model caching
- Simple HTTP API

**Why Exponential Backoff?**
- Handles transient failures
- Doesn't hammer system
- Configurable strategies
- Production-grade

**Why Hierarchical Logging?**
- Experiment → Run → Metric
- Traceable to source
- Easy aggregation
- Reproducible

## Performance Baselines

Approximate numbers (on 16GB RAM, no GPU):

| Model | Size | Tokens/sec | Memory |
|-------|------|-----------|--------|
| Phi-mini | 2.7B | ~35-40 | 3-4 GB |
| Llama 3.2 3B | 3B | ~25-30 | 6-7 GB |
| Mistral 7B | 7B | ~15-20 | 13-15 GB |

*Actual numbers vary by prompt, hardware, and temperature*

## Next Steps

1. **Run Full Benchmark**: See all 3 models on multiple tasks
2. **Analyze Patterns**: Which model is fastest? Most accurate?
3. **Temperature Study**: Compare output diversity at temp 0.0 vs 0.7
4. **Custom Prompts**: Add domain-specific test cases
5. **Integrate**: Use in production ML pipeline

## Support & Contributing

- **Issues**: Check `tests/` for common patterns
- **Custom Logic**: Extend in `experiments/protocols.py`
- **New Models**: Add to `config/default.yaml`
- **Bug Reports**: Include `metadata.json` and logs

---

**Last Updated**: March 2024
**Status**: Production-Ready
**License**: MIT
